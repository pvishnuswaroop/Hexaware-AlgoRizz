"""Seed demo users, the three sample challenges and five SYNTHETIC candidate sessions.

    python -m app.seed.seed            # seed if empty
    python -m app.seed.seed --reset    # wipe all data and reseed

Synthetic sessions are flagged is_synthetic=True. Their prompts, code, test outcomes and
debugging outcomes are scripted; token counts are ESTIMATES (usage_source="seed_synthetic").
Context sizes come from the real context optimizer, bug injections come from the real
bug injector, and FINAL SCORES ARE COMPUTED BY THE REAL SCORING ENGINE - nothing is hardcoded.
"""
from __future__ import annotations

import sys
from datetime import timedelta

from sqlalchemy import select, text

from ..database import Base, SessionLocal, engine
from ..models import (
    AssessmentSession,
    AuditLog,
    BugInjection,
    Challenge,
    CodeSubmission,
    PromptHistory,
    TestCase,
    TestExecutionResult,
    TokenUsage,
    User,
    utcnow,
)
from ..security import hash_password
from ..services.bug_injector import candidate_mutations, changed_lines, explanation_matches
from ..services.context_optimizer import build_messages, cache_key
from ..services.scoring import persist_score, score_prompt
from ..services.token_service import estimate_tokens
from .challenges_data import CHALLENGES

ADMIN = ("admin@example.com", "Platform Administrator", "Admin@123")
DEMO_CANDIDATE = ("candidate@example.com", "Demo Candidate", "Candidate@123")
SYNTH_PASSWORD = "Candidate@123"

LOOP_SOLUTION = '''import sys


def main():
    data = sys.stdin.read().split()
    nums = [int(x) for x in data[1:1 + int(data[0])]] if data else []
    first = second = None
    for x in nums:
        if first is None or x > first:
            first, second = x, first
        elif x != first and (second is None or x > second):
            second = x
    print("NONE" if second is None else second)


if __name__ == "__main__":
    main()
'''

PROFILES = [
    {
        "name": "Aisha Khan", "email": "aisha.khan@example.com", "language": "python", "days_ago": 4,
        "status": "completed",
        "events": [
            ("prompt", "Write a Python program that reads from stdin: the first line is n, the second line has n "
                       "space-separated integers. Print the second largest unique (distinct) value. Duplicates count "
                       "once. Handle edge cases: empty list (n = 0), a single element, all values identical, negative "
                       "numbers. Print NONE if a second distinct value does not exist. n can be up to 10^5 and values "
                       "up to 10^9 in absolute value, so keep it efficient (O(n log n) or O(n)).", "ref"),
            ("run", []),
            ("debug", "correct", "The bug removed the set() de-duplication on line 5, so duplicate maximum values "
                                 "were counted twice. I restored set(nums) so values are unique again."),
        ],
    },
    {
        "name": "Ben Carter", "email": "ben.carter@example.com", "language": "python", "days_ago": 3,
        "status": "completed",
        "events": [
            ("prompt", "Write python code to find the second largest number in a list.", "naive"),
            ("run", ["Duplicate maximum", "All equal", "Single element", "Empty list", "Negatives with duplicates",
                     "Large input", "Extreme values"]),
            ("prompt", "The numbers can contain duplicates; I need the second largest DISTINCT value. Read n on the "
                       "first line and the numbers on the second line from stdin. If there are fewer than two "
                       "distinct values or the list is empty, print NONE. Values can be negative.", "ref"),
            ("run", []),
            ("debug", "correct", "fixed it"),
        ],
    },
    {
        "name": "Chen Li", "email": "chen.li@example.com", "language": "python", "days_ago": 3,
        "status": "completed", "token_budget": 3000,
        "events": [
            ("prompt", "second largest number python", "naive"),
            ("run", ["Duplicate maximum", "All equal", "Single element", "Empty list", "Negatives with duplicates",
                     "Large input", "Extreme values"]),
            ("prompt", "second largest number python please", "naive"),
            ("prompt", "second largest number in python please fix", "naive"),
            ("run", ["Duplicate maximum", "All equal", "Single element", "Empty list", "Negatives with duplicates",
                     "Large input", "Extreme values"]),
            ("prompt", "It fails when there are duplicates, fix the code so the largest unique values are used", "ref"),
            ("run", ["Empty list"]),
            ("prompt", "Still failing one hidden test, maybe empty input? print NONE for empty list", "ref"),
            ("prompt", "Still failing one hidden test, maybe empty input? print NONE for empty list", "ref"),
            ("run", []),
            ("debug", "partial", "I think the sorting order is wrong"),
        ],
    },
    {
        "name": "Diego Ramos", "email": "diego.ramos@example.com", "language": "python", "days_ago": 2,
        "status": "expired",
        "events": [
            ("prompt", "Give me code for second largest", "naive"),
            ("run", ["Duplicate maximum", "All equal", "Single element", "Empty list", "Negatives with duplicates",
                     "Large input", "Extreme values"]),
            ("prompt", "Make it handle duplicates by sorting the list from the input and printing the second element",
             "naive"),
            ("edit", LOOP_SOLUTION.replace('    print("NONE" if second is None else second)', '    print(second)')),
            ("run", ["All equal", "Single element", "Empty list"]),
        ],
    },
    {
        "name": "Emma Wilson", "email": "emma.wilson@example.com", "language": "javascript", "days_ago": 1,
        "status": "completed",
        "events": [
            ("prompt", "Write a Node.js program reading stdin: first line n, then n space-separated integers. Output "
                       "the second largest distinct value, or NONE when it does not exist.", "naive"),
            ("run", ["Duplicate maximum", "All equal", "Single element", "Empty list", "Negatives with duplicates",
                     "Extreme values"]),
            ("prompt", "Update it: remove duplicates first (use a Set), handle the empty list (n = 0), a single "
                       "element and all-identical values by printing NONE, and support negative numbers. Input size "
                       "up to 10^5, values up to 10^9, so keep it O(n log n).", "ref"),
            ("run", []),
            ("debug", "correct", "The injected bug dropped the Set, so duplicates were no longer removed and the "
                                 "maximum could be reported twice. Re-added new Set(nums) for unique values."),
        ],
    },
]


def _fake_results(challenge, kinds, failing: list[str]):
    results = []
    for t in challenge.test_cases:
        if t.kind not in kinds:
            continue
        ok = t.name not in failing
        results.append({
            "test_case_id": t.id, "kind": t.kind, "name": t.name, "passed": ok,
            "status": "passed" if ok else ("runtime_error" if t.name in ("Empty list", "Single element", "All equal", "Single") and not ok else "wrong_answer"),
            "time_ms": 40 + (t.id * 7) % 60, "input": t.input_data, "expected": t.expected_output,
            "actual": t.expected_output if ok else "", "stderr": "",
        })
    return results


def _add_run(db, s, sub, stage, results, when):
    def c(kind, passed=None):
        return sum(1 for r in results if r["kind"] == kind and (passed is None or r["passed"] == passed))

    run = TestExecutionResult(
        session_id=s.id, submission_id=sub.id, run_number=len(s.test_runs) + 1, stage=stage,
        total=len(results), passed=sum(r["passed"] for r in results),
        public_total=c("public"), public_passed=c("public", True), hidden_total=c("hidden"),
        hidden_passed=c("hidden", True), debug_total=c("debug"), debug_passed=c("debug", True),
        results=results, execution_mode="seed-synthetic", duration_ms=600, created_at=when,
    )
    db.add(run)
    s.test_runs.append(run)
    db.flush()
    return run


def _add_sub(db, s, code, source, stage, when, prompt_id=None):
    sub = CodeSubmission(session_id=s.id, revision_number=len(s.submissions) + 1, code=code, language=s.language,
                         source=source, stage=stage, prompt_id=prompt_id, created_at=when)
    db.add(sub)
    s.submissions.append(sub)
    db.flush()
    return sub


def seed_synthetic_session(db, profile, challenge):
    user = User(email=profile["email"], full_name=profile["name"], password_hash=hash_password(SYNTH_PASSWORD),
                role="candidate")
    db.add(user)
    db.flush()
    lang = profile["language"]
    start = utcnow() - timedelta(days=profile["days_ago"], hours=2)
    budget = profile.get("token_budget", challenge.token_budget)
    s = AssessmentSession(candidate_id=user.id, challenge_id=challenge.id, language=lang, status="in_progress",
                          assigned_at=start - timedelta(hours=20), started_at=start,
                          deadline_at=start + timedelta(minutes=challenge.time_limit_minutes),
                          token_budget=budget, tokens_used=0, is_synthetic=True,
                          current_code=challenge.starter_code.get(lang, ""))
    db.add(s)
    db.flush()
    s.challenge = challenge
    db.add(AuditLog(user_id=user.id, session_id=s.id, action="session_started", details={"synthetic": True},
                    created_at=start))
    when = start
    code = s.current_code
    cache_keys: dict[str, PromptHistory] = {}
    for ev in profile["events"]:
        when = when + timedelta(minutes=3)
        kind = ev[0]
        if kind == "prompt":
            prompt_text, which = ev[1], ev[2]
            gen = (challenge.reference_solution if which == "ref" else challenge.mock_naive_solution)[lang]
            include = bool(code.strip()) and code != challenge.starter_code.get(lang, "")
            key = cache_key(prompt_text, code, include, lang)
            req = len(s.prompts) + 1
            if key in cache_keys:
                orig = cache_keys[key]
                p = PromptHistory(session_id=s.id, request_number=req, prompt_text=prompt_text,
                                  response_text=orig.response_text, generated_code=orig.generated_code,
                                  ai_mode="cache", is_cached=True,
                                  quality={"total": orig.quality.get("total"), "cached_from": orig.request_number},
                                  created_at=when)
                db.add(p)
                s.prompts.append(p)
                db.flush()
                u = TokenUsage(session_id=s.id, candidate_id=user.id, prompt_id=p.id, request_number=req,
                               input_tokens=0, output_tokens=0, total_tokens=0, is_estimated=False,
                               usage_source="cache_hit", model="cache", token_budget=budget,
                               cumulative_tokens=s.tokens_used, remaining_tokens=budget - s.tokens_used,
                               optimization={"cache_hit": True, "cached_from_request": orig.request_number},
                               created_at=when)
                db.add(u)
                s.token_usage.append(u)
                continue
            messages, report, summary = build_messages(s, challenge, prompt_text, code, include, lang)
            response = (f"[SYNTHETIC SEED DATA] Generated solution.\n\n```{lang}\n{gen.strip()}\n```")
            in_tok = report["estimated_input_tokens"]
            out_tok = estimate_tokens(response)
            quality = score_prompt(prompt_text, challenge.rubric)
            quality["_cache_key"] = key
            p = PromptHistory(session_id=s.id, request_number=req, prompt_text=prompt_text, response_text=response,
                              generated_code=gen, ai_mode="mock", is_cached=False, quality=quality, created_at=when)
            db.add(p)
            s.prompts.append(p)
            db.flush()
            cache_keys[key] = p
            s.tokens_used += in_tok + out_tok
            u = TokenUsage(session_id=s.id, candidate_id=user.id, prompt_id=p.id, request_number=req,
                           input_tokens=in_tok, output_tokens=out_tok, total_tokens=in_tok + out_tok,
                           is_estimated=True, usage_source="seed_synthetic", model="synthetic",
                           token_budget=budget, cumulative_tokens=s.tokens_used,
                           remaining_tokens=max(0, budget - s.tokens_used), optimization=report, created_at=when)
            db.add(u)
            s.token_usage.append(u)
            s.conversation_summary = summary
            code = gen
            _add_sub(db, s, code, "ai_generated", "coding", when, p.id)
        elif kind == "edit":
            code = ev[1]
            _add_sub(db, s, code, "candidate_edit", "coding", when)
        elif kind == "run":
            sub = _add_sub(db, s, code, "test_run", "coding", when)
            run = _add_run(db, s, sub, "coding", _fake_results(challenge, ("public", "hidden"), ev[1]), when)
            if run.passed == run.total:
                m = candidate_mutations(lang, code, challenge.bug_config.get("preferred_operators", []), s.id)[0]
                bug = BugInjection(session_id=s.id, operator=m.operator, strategy="mutation", seed=s.id,
                                   line_number=m.line_number, original_snippet=m.original_snippet,
                                   mutated_snippet=m.mutated_snippet, original_code=code, buggy_code=m.buggy_code,
                                   explanation_keywords=m.keywords, created_at=when)
                db.add(bug)
                s.bug_injection = bug
                s.status = "debugging"
                s.debugging_started_at = when
                _add_sub(db, s, m.buggy_code, "bug_injected", "debugging", when)
                code = m.buggy_code
                db.add(AuditLog(user_id=user.id, session_id=s.id, action="bug_injected",
                                details={"strategy": "mutation"}, created_at=when))
        elif kind == "debug":
            bug = s.bug_injection
            how, explanation = ev[1], ev[2]
            fixed = bug.original_code if how == "correct" else "# reviewed\n" + bug.buggy_code
            failing = [] if how == "correct" else ["Pairs of duplicates", "Exactly two distinct"]
            sub = _add_sub(db, s, fixed, "debug_submission", "debugging", when)
            run = _add_run(db, s, sub, "debugging", _fake_results(challenge, ("debug",), failing), when)
            bug.candidate_explanation = explanation
            bug.location_identified = bug.line_number in changed_lines(bug.buggy_code, fixed)
            bug.explanation_matched = explanation_matches(explanation, bug.explanation_keywords)
            bug.fixed = run.passed == run.total
            code = fixed
    s.current_code = code
    s.status = profile["status"]
    s.completed_at = (when + timedelta(minutes=4)) if profile["status"] == "completed" else s.deadline_at
    db.add(AuditLog(user_id=user.id, session_id=s.id,
                    action="session_completed" if profile["status"] == "completed" else "session_expired",
                    details={"synthetic": True}, created_at=s.completed_at))
    db.flush()
    persist_score(db, s)
    return s


def reset(db):
    tables = ["assessment_audit_logs", "scores", "bug_injections", "token_usage", "test_execution_results",
              "code_submissions", "prompt_history", "assessment_sessions", "test_cases", "challenges", "users"]
    for t in tables:
        db.execute(text(f"DELETE FROM {t}"))
    db.commit()


def seed(db, with_synthetic: bool = True) -> dict:
    if db.scalar(select(User).where(User.email == ADMIN[0])):
        return {"seeded": False, "reason": "Data already present (use --reset to reseed)"}
    admin = User(email=ADMIN[0], full_name=ADMIN[1], password_hash=hash_password(ADMIN[2]), role="admin")
    demo = User(email=DEMO_CANDIDATE[0], full_name=DEMO_CANDIDATE[1], password_hash=hash_password(DEMO_CANDIDATE[2]),
                role="candidate")
    db.add_all([admin, demo])
    db.flush()
    challenges = []
    for data in CHALLENGES:
        data = dict(data)
        tcs = data.pop("test_cases")
        c = Challenge(created_by=admin.id, **data)
        for i, t in enumerate(tcs):
            c.test_cases.append(TestCase(order_index=i, **t))
        db.add(c)
        challenges.append(c)
    db.flush()
    for c, lang in [(challenges[0], "python"), (challenges[1], "javascript"), (challenges[2], "python")]:
        db.add(AssessmentSession(candidate_id=demo.id, challenge_id=c.id, language=lang, token_budget=c.token_budget))
    if with_synthetic:
        for profile in PROFILES:
            seed_synthetic_session(db, profile, challenges[0])
    db.commit()
    return {"seeded": True, "challenges": len(challenges), "synthetic_sessions": len(PROFILES) if with_synthetic else 0}


def main():
    Base.metadata.create_all(engine)  # no-op if Alembic already created the tables
    db = SessionLocal()
    try:
        if "--reset" in sys.argv:
            reset(db)
            print("All data removed.")
        result = seed(db)
        print(result)
        if result.get("seeded"):
            print("\nDemo logins:")
            print(f"  Admin:     {ADMIN[0]} / {ADMIN[2]}")
            print(f"  Candidate: {DEMO_CANDIDATE[0]} / {DEMO_CANDIDATE[2]}")
            print(f"  Synthetic candidates (e.g. {PROFILES[0]['email']}) / {SYNTH_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
