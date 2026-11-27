import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { downloadExcel, errorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Alert, Spinner } from "./ui";

const NAV = [
  ["/admin", "Overview", "#", true],
  ["/admin/challenges", "Challenges", "{}"],
  ["/admin/candidates", "Candidates", "@"],
  ["/admin/results", "Assessment Results", "%"],
  ["/admin/tokens", "Token Analytics", "~"],
  ["/admin/audit", "Audit Log", "!"],
];

export default function AdminLayout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState(null);

  async function exportExcel() {
    setBusy(true);
    setMsg(null);
    try {
      const name = await downloadExcel();
      setMsg({ type: "success", text: `Downloaded ${name}` });
    } catch (e) {
      setMsg({ type: "error", text: errorMessage(e) });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="admin-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">&lt;/&gt;</span> CodeAssess</div>
        {NAV.map(([to, label, icon, end]) => (
          <NavLink key={to} to={to} end={end} className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
            <span className="nav-icon mono">{icon}</span>{label}
          </NavLink>
        ))}
        <div className="sidebar-foot">Signed in as<br /><strong style={{ color: "#fff" }}>{user?.full_name}</strong></div>
      </aside>
      <div className="admin-main">
        <header className="topbar">
          <div className="muted">Administrator console</div>
          <div className="row">
            <button className="btn accent" onClick={exportExcel} disabled={busy}>
              {busy ? <Spinner /> : null} Download Excel
            </button>
            <button className="btn" onClick={() => { logout(); nav("/login"); }}>Log out</button>
          </div>
        </header>
        {msg && <div style={{ padding: "12px 28px 0" }}><Alert type={msg.type} onClose={() => setMsg(null)}>{msg.text}</Alert></div>}
        <Outlet />
      </div>
    </div>
  );
}
