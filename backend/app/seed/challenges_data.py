"""Sample challenges. Challenge 1 is the minimum-scope demonstration."""

# ---------------------------------------------------------------- Challenge 1

C1_PY_REF = '''import sys


def second_largest_unique(nums):
    unique = sorted(set(nums), reverse=True)
    if len(unique) < 2:
        return None
    return unique[1]


def main():
    data = sys.stdin.read().split()
    if not data:
        print("NONE")
        return
    n = int(data[0])
    nums = list(map(int, data[1:1 + n]))
    result = second_largest_unique(nums)
    print("NONE" if result is None else result)


if __name__ == "__main__":
    main()
'''

C1_PY_NAIVE = '''import sys

data = sys.stdin.read().split()
nums = list(map(int, data[1:]))
nums.sort()
print(nums[-2])
'''

C1_PY_BUGGY = C1_PY_REF.replace("sorted(set(nums), reverse=True)", "sorted(nums, reverse=True)")

C1_JS_REF = '''const data = require("fs").readFileSync(0, "utf8").trim().split(/\\s+/).filter(Boolean);

function secondLargestUnique(nums) {
  const unique = [...new Set(nums)].sort((a, b) => b - a);
  if (unique.length < 2) return null;
  return unique[1];
}

if (data.length === 0) {
  console.log("NONE");
} else {
  const n = parseInt(data[0], 10);
  const nums = data.slice(1, 1 + n).map(Number);
  const result = secondLargestUnique(nums);
  console.log(result === null ? "NONE" : String(result));
}
'''

C1_JS_NAIVE = '''const data = require("fs").readFileSync(0, "utf8").trim().split(/\\s+/).map(Number);
const nums = data.slice(1).sort((a, b) => a - b);
console.log(String(nums[nums.length - 2]));
'''

C1_JS_BUGGY = C1_JS_REF.replace("[...new Set(nums)]", "[...nums]")

_big = [(i * 7919) % 1000 for i in range(1000)] + [999, 999]
C1_BIG_INPUT = f"{len(_big)}\n" + " ".join(map(str, _big))

CHALLENGE_1 = {
    "slug": "second-largest-unique",
    "title": "Second-Largest Unique Number",
    "difficulty": "easy",
    "description": (
        "Given a list of integers, return the second-largest **unique** (distinct) value.\n\n"
        "Duplicates count only once: in `[5, 5, 3]` the distinct values are `5` and `3`, so the answer is `3`.\n"
        "If the list contains fewer than two distinct values (including an empty list), print `NONE`."
    ),
    "input_format": "Line 1: an integer n (0 <= n <= 100000).\nLine 2: n space-separated integers (may be missing when n = 0).",
    "output_format": "A single line: the second-largest distinct integer, or NONE if it does not exist.",
    "constraints": "0 <= n <= 10^5; each value -10^9 <= a[i] <= 10^9. Aim for O(n log n) or better. Read from standard input, write to standard output.",
    "examples": [
        {"input": "5\n3 1 4 4 5", "output": "4", "explanation": "Distinct values: 5, 4, 3, 1 -> second largest is 4."},
        {"input": "4\n10 10 9 8", "output": "9", "explanation": "10 appears twice but counts once."},
        {"input": "3\n7 7 7", "output": "NONE", "explanation": "Only one distinct value."},
    ],
    "supported_languages": ["python", "javascript"],
    "time_limit_minutes": 45,
    "token_budget": 12000,
    "starter_code": {
        "python": "import sys\n\n\ndef main():\n    data = sys.stdin.read().split()\n    # TODO: implement\n\n\nif __name__ == \"__main__\":\n    main()\n",
        "javascript": "const data = require(\"fs\").readFileSync(0, \"utf8\").trim().split(/\\s+/);\n// TODO: implement\n",
    },
    "reference_solution": {"python": C1_PY_REF, "javascript": C1_JS_REF},
    "mock_naive_solution": {"python": C1_PY_NAIVE, "javascript": C1_JS_NAIVE},
    "bug_config": {
        "description": "Known deterministic bug: the de-duplication step is removed (set() dropped), so duplicates of the maximum are returned as the 'second largest'.",
        "preferred_operators": ["remove_dedup", "flip_comparison", "off_by_one_index"],
        "fallback": {
            "python": {"operator": "remove_dedup", "line_number": 5, "buggy_code": C1_PY_BUGGY,
                       "original_snippet": "set(nums)", "mutated_snippet": "nums",
                       "keywords": ["duplicate", "unique", "distinct", "set", "dedup", "repeated"]},
            "javascript": {"operator": "remove_dedup", "line_number": 4, "buggy_code": C1_JS_BUGGY,
                           "original_snippet": "new Set(nums)", "mutated_snippet": "nums",
                           "keywords": ["duplicate", "unique", "distinct", "set", "dedup", "repeated"]},
        },
    },
    "rubric": {
        "problem_understanding": {
            "labels": ["mentions 'second'", "mentions largest/maximum", "mentions unique/distinct values"],
            "groups": [["second"], ["largest", "maximum", "biggest", "highest", "max"],
                       ["unique", "distinct", "different values", "dedup", "remove duplicates"]],
        },
        "io_requirements": {
            "labels": ["input source (stdin)", "input layout (n then numbers)", "output format (print / NONE)"],
            "groups": [["stdin", "standard input", "input", "read"],
                       ["first line", "line 1", "n integers", "count", "space-separated", "space separated", "two lines", "second line"],
                       ["print", "output", "stdout", "none"]],
        },
        "edge_cases": {
            "labels": ["empty list", "duplicates", "all values equal / single value", "negative numbers"],
            "groups": [["empty", "n = 0", "n=0", "no numbers", "zero elements"],
                       ["duplicate", "repeated", "same value", "appears twice"],
                       ["all equal", "all the same", "identical", "single", "one element", "only one", "fewer than two", "less than two", "one distinct"],
                       ["negative"]],
        },
        "constraints": {
            "labels": ["input size (10^5)", "value range (10^9)", "efficiency / complexity", "NONE behaviour when no answer"],
            "groups": [["10^5", "100000", "large input", "1e5"],
                       ["10^9", "1e9", "range", "big values", "large values"],
                       ["o(n", "efficient", "complexity", "linear", "performance", "fast"],
                       ["none", "does not exist", "doesn't exist", "no second", "not exist"]],
        },
        "improvement": {"similarity_threshold": 0.75, "max_efficient_prompts": 4},
    },
    "test_cases": [
        {"kind": "public", "name": "Basic example", "input_data": "5\n3 1 4 4 5", "expected_output": "4"},
        {"kind": "public", "name": "Duplicate maximum", "input_data": "4\n10 10 9 8", "expected_output": "9"},
        {"kind": "public", "name": "All equal", "input_data": "3\n7 7 7", "expected_output": "NONE"},
        {"kind": "hidden", "name": "Single element", "input_data": "1\n42", "expected_output": "NONE"},
        {"kind": "hidden", "name": "Empty list", "input_data": "0\n", "expected_output": "NONE"},
        {"kind": "hidden", "name": "Negatives with duplicates", "input_data": "6\n-5 -1 -3 -1 -2 -5", "expected_output": "-2"},
        {"kind": "hidden", "name": "Two values", "input_data": "2\n100 -100", "expected_output": "-100"},
        {"kind": "hidden", "name": "Large input", "input_data": C1_BIG_INPUT, "expected_output": "998"},
        {"kind": "hidden", "name": "Extreme values", "input_data": "5\n1000000000 -1000000000 999999999 1000000000 0", "expected_output": "999999999"},
        {"kind": "debug", "name": "Pairs of duplicates", "input_data": "6\n9 9 8 8 7 7", "expected_output": "8"},
        {"kind": "debug", "name": "Exactly two distinct", "input_data": "2\n3 5", "expected_output": "3"},
        {"kind": "debug", "name": "Ascending", "input_data": "4\n1 2 3 4", "expected_output": "3"},
        {"kind": "debug", "name": "All negative", "input_data": "3\n-1 -1 -2", "expected_output": "-2"},
        {"kind": "debug", "name": "Descending", "input_data": "5\n5 4 3 2 1", "expected_output": "4"},
        {"kind": "debug", "name": "Single", "input_data": "1\n8", "expected_output": "NONE"},
    ],
}

# ---------------------------------------------------------------- Challenge 2

C2_PY_REF = '''import sys

PAIRS = {")": "(", "]": "[", "}": "{"}


def is_balanced(text):
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in PAIRS:
            if not stack or stack[-1] != PAIRS[ch]:
                return False
            stack.pop()
    return len(stack) == 0


def main():
    line = sys.stdin.readline().rstrip("\\n")
    print("YES" if is_balanced(line) else "NO")


if __name__ == "__main__":
    main()
'''

C2_PY_NAIVE = '''import sys

s = sys.stdin.readline().strip()
ok = s.count("(") == s.count(")") and s.count("[") == s.count("]") and s.count("{") == s.count("}")
print("YES" if ok else "NO")
'''

C2_JS_REF = '''const line = require("fs").readFileSync(0, "utf8").split("\\n")[0].replace(/\\r$/, "");
const pairs = { ")": "(", "]": "[", "}": "{" };

function isBalanced(text) {
  const stack = [];
  for (const ch of text) {
    if ("([{".includes(ch)) {
      stack.push(ch);
    } else if (ch in pairs) {
      if (stack.length === 0 || stack.at(-1) !== pairs[ch]) return false;
      stack.pop();
    }
  }
  return stack.length === 0;
}

console.log(isBalanced(line) ? "YES" : "NO");
'''

C2_JS_NAIVE = '''const s = require("fs").readFileSync(0, "utf8").trim();
const count = (c) => s.split(c).length - 1;
console.log(count("(") === count(")") && count("[") === count("]") && count("{") === count("}") ? "YES" : "NO");
'''

CHALLENGE_2 = {
    "slug": "balanced-brackets",
    "title": "Balanced Brackets",
    "difficulty": "medium",
    "description": (
        "Decide whether the brackets `()`, `[]` and `{}` in a line of text are balanced: every opening bracket "
        "is closed by the same type, in the correct order. All other characters are ignored. "
        "An empty line is balanced."
    ),
    "input_format": "A single line of text (may be empty).",
    "output_format": "YES if balanced, otherwise NO.",
    "constraints": "Line length up to 10^5 characters. O(n) time expected.",
    "examples": [
        {"input": "([]{})", "output": "YES", "explanation": "Properly nested."},
        {"input": "([)]", "output": "NO", "explanation": "Closed in the wrong order."},
    ],
    "supported_languages": ["python", "javascript"],
    "time_limit_minutes": 45,
    "token_budget": 12000,
    "starter_code": {
        "python": "import sys\n\n\ndef main():\n    line = sys.stdin.readline().rstrip(\"\\n\")\n    # TODO: implement\n\n\nif __name__ == \"__main__\":\n    main()\n",
        "javascript": "const line = require(\"fs\").readFileSync(0, \"utf8\").split(\"\\n\")[0];\n// TODO: implement\n",
    },
    "reference_solution": {"python": C2_PY_REF, "javascript": C2_JS_REF},
    "mock_naive_solution": {"python": C2_PY_NAIVE, "javascript": C2_JS_NAIVE},
    "bug_config": {
        "description": "Known deterministic bug: the top of the stack is read from the wrong end (stack[0] instead of stack[-1]).",
        "preferred_operators": ["off_by_one_index", "flip_comparison"],
        "fallback": {
            "python": {"operator": "off_by_one_index", "line_number": 12,
                       "buggy_code": C2_PY_REF.replace("stack[-1]", "stack[0]"),
                       "original_snippet": "stack[-1]", "mutated_snippet": "stack[0]",
                       "keywords": ["index", "top", "last", "stack", "position", "wrong end"]},
            "javascript": {"operator": "off_by_one_index", "line_number": 10,
                           "buggy_code": C2_JS_REF.replace("stack.at(-1)", "stack.at(0)"),
                           "original_snippet": "stack.at(-1)", "mutated_snippet": "stack.at(0)",
                           "keywords": ["index", "top", "last", "stack", "position", "wrong end"]},
        },
    },
    "rubric": {
        "problem_understanding": {
            "labels": ["brackets / parentheses", "balanced / matching", "order / nesting"],
            "groups": [["bracket", "parenthes", "brace"], ["balanced", "match", "valid"], ["order", "nest", "stack"]],
        },
        "io_requirements": {
            "labels": ["reads a line from stdin", "prints YES/NO"],
            "groups": [["stdin", "standard input", "read", "line"], ["yes", "no", "print", "output"]],
        },
        "edge_cases": {
            "labels": ["empty line", "unclosed openers", "closer without opener", "other characters ignored"],
            "groups": [["empty"], ["unclosed", "left open", "extra open", "remaining"],
                       ["no opener", "closing first", "starts with", "unmatched closing", "extra clos"],
                       ["other character", "ignore", "letters", "non-bracket"]],
        },
        "constraints": {
            "labels": ["length up to 10^5", "O(n)"],
            "groups": [["10^5", "100000", "long", "large"], ["o(n", "linear", "efficient", "complexity"]],
        },
        "improvement": {"similarity_threshold": 0.75, "max_efficient_prompts": 4},
    },
    "test_cases": [
        {"kind": "public", "name": "Nested mix", "input_data": "([]{})", "expected_output": "YES"},
        {"kind": "public", "name": "Wrong order", "input_data": "([)]", "expected_output": "NO"},
        {"kind": "public", "name": "Only openers", "input_data": "(((", "expected_output": "NO"},
        {"kind": "hidden", "name": "Empty line", "input_data": "", "expected_output": "YES"},
        {"kind": "hidden", "name": "Closer first", "input_data": "}", "expected_output": "NO"},
        {"kind": "hidden", "name": "Deep nesting", "input_data": "{[()()]}", "expected_output": "YES"},
        {"kind": "hidden", "name": "Other characters", "input_data": "abc(d)e[f]{g}", "expected_output": "YES"},
        {"kind": "hidden", "name": "Long input", "input_data": "(" * 5000 + ")" * 5000, "expected_output": "YES"},
        {"kind": "hidden", "name": "Missing closer", "input_data": "(()", "expected_output": "NO"},
        {"kind": "debug", "name": "Square inside round", "input_data": "([])", "expected_output": "YES"},
        {"kind": "debug", "name": "Square inside curly", "input_data": "{[]}", "expected_output": "YES"},
        {"kind": "debug", "name": "Crossed", "input_data": "[(])", "expected_output": "NO"},
        {"kind": "debug", "name": "Sequence", "input_data": "(())[]", "expected_output": "YES"},
        {"kind": "debug", "name": "Reversed pair", "input_data": "][", "expected_output": "NO"},
    ],
}

# ---------------------------------------------------------------- Challenge 3

C3_PY_REF = '''import re
import sys
from collections import Counter


def top_k_words(text, k):
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return ranked[:k]


def main():
    parts = sys.stdin.read().split("\\n", 1)
    k = int(parts[0].strip() or 0)
    text = parts[1] if len(parts) > 1 else ""
    for word, count in top_k_words(text, k):
        print(f"{word} {count}")


if __name__ == "__main__":
    main()
'''

C3_PY_NAIVE = '''import sys
from collections import Counter

lines = sys.stdin.read().split("\\n", 1)
k = int(lines[0])
words = lines[1].split() if len(lines) > 1 else []
for word, count in Counter(words).most_common(k):
    print(word, count)
'''

C3_JS_REF = '''const input = require("fs").readFileSync(0, "utf8");
const nl = input.indexOf("\\n");
const k = parseInt((nl === -1 ? input : input.slice(0, nl)).trim() || "0", 10);
const text = nl === -1 ? "" : input.slice(nl + 1);

const counts = new Map();
for (const w of text.toLowerCase().match(/[a-z]+/g) || []) {
  counts.set(w, (counts.get(w) || 0) + 1);
}
const ranked = [...counts.entries()].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1));
const lines = ranked.slice(0, k).map(([w, c]) => `${w} ${c}`);
if (lines.length) console.log(lines.join("\\n"));
'''

C3_JS_NAIVE = '''const [first, ...rest] = require("fs").readFileSync(0, "utf8").split("\\n");
const k = Number(first);
const counts = {};
for (const w of rest.join(" ").split(/\\s+/).filter(Boolean)) counts[w] = (counts[w] || 0) + 1;
Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, k).forEach(([w, c]) => console.log(w + " " + c));
'''

CHALLENGE_3 = {
    "slug": "top-k-frequent-words",
    "title": "Top-K Frequent Words",
    "difficulty": "medium",
    "description": (
        "Print the k most frequent words of a text. A word is a maximal run of letters a-z, compared "
        "case-insensitively (output in lowercase); every other character is a separator. "
        "Sort by frequency (highest first); break ties alphabetically. If there are fewer than k distinct words, print them all."
    ),
    "input_format": "Line 1: integer k (0 <= k <= 1000).\nLine 2 onwards: the text (may be empty or span several lines).",
    "output_format": "Up to k lines, each `word count`. Print nothing when there are no words or k = 0.",
    "constraints": "Text length up to 10^6 characters.",
    "examples": [
        {"input": "2\nthe cat and the hat", "output": "the 2\nand 1", "explanation": "'and', 'cat', 'hat' tie at 1 -> alphabetical."},
    ],
    "supported_languages": ["python", "javascript"],
    "time_limit_minutes": 60,
    "token_budget": 15000,
    "starter_code": {
        "python": "import sys\n\n\ndef main():\n    data = sys.stdin.read()\n    # TODO: implement\n\n\nif __name__ == \"__main__\":\n    main()\n",
        "javascript": "const input = require(\"fs\").readFileSync(0, \"utf8\");\n// TODO: implement\n",
    },
    "reference_solution": {"python": C3_PY_REF, "javascript": C3_JS_REF},
    "mock_naive_solution": {"python": C3_PY_NAIVE, "javascript": C3_JS_NAIVE},
    "bug_config": {
        "description": "Known deterministic bug: the tie-break key uses the count instead of the word, so ties are not alphabetical.",
        "preferred_operators": ["off_by_one_index", "reverse_sort", "flip_comparison"],
        "fallback": {
            "python": {"operator": "off_by_one_index", "line_number": 9,
                       "buggy_code": C3_PY_REF.replace("(-kv[1], kv[0])", "(-kv[1], kv[1])"),
                       "original_snippet": "kv[0]", "mutated_snippet": "kv[1]",
                       "keywords": ["tie", "alphabetical", "sort", "key", "index", "order"]},
            "javascript": {"operator": "flip_comparison", "line_number": 10,
                           "buggy_code": C3_JS_REF.replace("(a[0] < b[0] ? -1 : 1)", "(a[0] < b[0] ? 1 : -1)"),
                           "original_snippet": "a[0] < b[0] ? -1 : 1", "mutated_snippet": "a[0] < b[0] ? 1 : -1",
                           "keywords": ["tie", "alphabetical", "sort", "order", "comparison", "reverse"]},
        },
    },
    "rubric": {
        "problem_understanding": {
            "labels": ["word frequency / count", "top k", "tie-break alphabetically"],
            "groups": [["frequen", "count", "occurrence"], ["top k", "top-k", "k most", "most frequent", "first k"],
                       ["tie", "alphabetical", "lexicographic"]],
        },
        "io_requirements": {
            "labels": ["k on first line", "text afterwards", "'word count' output lines"],
            "groups": [["first line", "line 1", "k is"], ["text", "second line", "remaining"],
                       ["word count", "each line", "print", "output"]],
        },
        "edge_cases": {
            "labels": ["case-insensitive", "punctuation", "k larger than distinct words", "empty text / k=0"],
            "groups": [["case", "lowercase", "lower case"], ["punctuation", "non-letter", "separator", "a-z"],
                       ["fewer than k", "less than k", "k larger", "k greater", "more than"], ["empty", "k = 0", "k=0", "no words"]],
        },
        "constraints": {
            "labels": ["large text 10^6", "efficient"],
            "groups": [["10^6", "1000000", "large", "long text"], ["efficient", "o(n", "complexity", "linear", "fast"]],
        },
        "improvement": {"similarity_threshold": 0.75, "max_efficient_prompts": 4},
    },
    "test_cases": [
        {"kind": "public", "name": "Example", "input_data": "2\nthe cat and the hat", "expected_output": "the 2\nand 1"},
        {"kind": "public", "name": "Case and punctuation", "input_data": "3\nHello, hello! World.", "expected_output": "hello 2\nworld 1"},
        {"kind": "hidden", "name": "k larger than words", "input_data": "5\na b c", "expected_output": "a 1\nb 1\nc 1"},
        {"kind": "hidden", "name": "k = 0", "input_data": "0\nsome words here", "expected_output": ""},
        {"kind": "hidden", "name": "Empty text", "input_data": "2\n", "expected_output": ""},
        {"kind": "hidden", "name": "Apostrophes split words", "input_data": "1\nIt's it IS is", "expected_output": "is 2"},
        {"kind": "hidden", "name": "Three-way tie", "input_data": "3\nb a c b a c d", "expected_output": "a 2\nb 2\nc 2"},
        {"kind": "hidden", "name": "Multi-line text", "input_data": "2\nRed blue\nred GREEN\nblue red", "expected_output": "red 3\nblue 2"},
        {"kind": "debug", "name": "Tie pairs", "input_data": "2\nzeta alpha zeta alpha beta", "expected_output": "alpha 2\nzeta 2"},
        {"kind": "debug", "name": "Distinct counts", "input_data": "3\ndog cat dog bird cat dog", "expected_output": "dog 3\ncat 2\nbird 1"},
        {"kind": "debug", "name": "Two singles", "input_data": "2\ny x", "expected_output": "x 1\ny 1"},
        {"kind": "debug", "name": "Mixed case", "input_data": "1\nB b A a a", "expected_output": "a 3"},
    ],
}

CHALLENGES = [CHALLENGE_1, CHALLENGE_2, CHALLENGE_3]
