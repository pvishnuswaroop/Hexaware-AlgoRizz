export const fmtNum = (n) => (n === null || n === undefined ? "-" : Number(n).toLocaleString());
export const fmtDate = (iso) => (iso ? new Date(iso).toLocaleString() : "-");
export const fmtScore = (v) => (v === null || v === undefined ? "-" : Number(v).toFixed(v % 1 ? 1 : 0));
export function fmtDuration(seconds) {
  if (seconds === null || seconds === undefined) return "--:--";
  const s = Math.max(0, Math.floor(seconds));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  const pad = (x) => String(x).padStart(2, "0");
  return h ? `${h}:${pad(m)}:${pad(sec)}` : `${pad(m)}:${pad(sec)}`;
}
export const STATUS_LABEL = {
  assigned: "Not started",
  in_progress: "Coding",
  debugging: "Debugging",
  completed: "Completed",
  expired: "Expired",
};
// Validated categorical palette (dataviz reference slots 1-3) + reserved status colours
export const SERIES = ["#257de0", "#f47230", "#00b894"];
export const STATUS_COLORS = { ok: "#1f8a4c", warning: "#b7791f", high: "#c2410c", exhausted: "#c53030" };
