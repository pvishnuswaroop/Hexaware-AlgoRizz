import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { errorMessage } from "../api/client";
import { Alert, Spinner } from "../components/ui";
import { useAuth } from "../context/AuthContext";

const DEMO = [
  ["Administrator", "admin@example.com", "Admin@123"],
  ["Candidate", "candidate@example.com", "Candidate@123"],
  ["Synthetic candidate", "aisha.khan@example.com", "Candidate@123"],
];

export default function Login() {
  const { user, login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={user.role === "admin" ? "/admin" : "/candidate"} replace />;

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const u = await login(email.trim(), password);
      nav(u.role === "admin" ? "/admin" : "/candidate");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-page">
      <section className="login-hero">
        <div className="brand" style={{ padding: 0 }}><span className="brand-mark">&lt;/&gt;</span> CodeAssess</div>
        <h1>AI-assisted coding assessments, scored transparently.</h1>
        <ul>
          <li>Candidates prompt an AI assistant, refine, run tests in an isolated sandbox and debug an injected bug.</li>
          <li>Every point of the 100-point score is rule-based and explained.</li>
          <li>Token usage is tracked per request against a budget.</li>
        </ul>
      </section>
      <section className="login-form">
        <form className="card stack" onSubmit={submit}>
          <div>
            <h2>Sign in</h2>
            <p className="muted" style={{ margin: 0 }}>Use your administrator or candidate account.</p>
          </div>
          <Alert type="error">{error}</Alert>
          <div>
            <label htmlFor="email">Email</label>
            <input id="email" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </div>
          <div>
            <label htmlFor="password">Password</label>
            <input id="password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          <button className="btn primary" type="submit" disabled={busy}>{busy && <Spinner />} Sign in</button>
          <div className="demo-creds">
            <div className="small muted">Demo accounts (click to fill):</div>
            {DEMO.map(([label, em, pw]) => (
              <button type="button" key={em} className="btn sm" onClick={() => { setEmail(em); setPassword(pw); }}>
                <span className="grow" style={{ textAlign: "left", overflow: "hidden", textOverflow: "ellipsis" }}>{label}</span><span className="mono subtle small">{em}</span>
              </button>
            ))}
          </div>
        </form>
      </section>
    </div>
  );
}
