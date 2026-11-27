import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { errorMessage } from "../../api/client";
import { Alert, Loading, StatusBadge } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { fmtNum, fmtScore } from "../../utils/format";

export default function Assignments() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api.get("/api/candidate/assignments").then((r) => setItems(r.data)).catch((e) => setError(errorMessage(e))); }, []);

  return (
    <div className="cand-shell">
      <div className="cand-top">
        <div className="brand" style={{ color: "var(--text)", padding: 0 }}><span className="brand-mark" style={{ color: "#fff" }}>&lt;/&gt;</span> CodeAssess</div>
        <div className="row"><span className="muted">{user?.full_name}</span><button className="btn" onClick={() => { logout(); nav("/login"); }}>Log out</button></div>
      </div>
      <div className="page" style={{ maxWidth: 1000, margin: "0 auto", width: "100%" }}>
        <div><h1>Your coding assessments</h1>
          <p className="muted">Each assessment is timed from the moment you start it. You can use the AI assistant within a token budget.
            When all tests pass, a bug is injected into your code and you must find and fix it.</p></div>
        <Alert>{error}</Alert>
        {!items ? <Loading /> : items.length === 0 ? <div className="card empty">No assessments assigned yet.</div> : (
          <div className="stack">
            {items.map((a) => (
              <div key={a.session_id} className="card row between wrap">
                <div className="stack" style={{ gap: 4 }}>
                  <div className="row"><h3 style={{ margin: 0 }}>{a.challenge.title}</h3><StatusBadge status={a.status} /></div>
                  <div className="small muted">{a.challenge.difficulty} | {a.language} | {a.challenge.time_limit_minutes} minutes | {fmtNum(a.challenge.token_budget)} token budget</div>
                </div>
                <div className="row">
                  {a.score !== null && <strong>Score {fmtScore(a.score)} / 100</strong>}
                  <button className="btn primary" onClick={() => nav(`/candidate/session/${a.session_id}`)}>
                    {a.status === "assigned" ? "Open" : ["completed", "expired"].includes(a.status) ? "View result" : "Continue"}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
