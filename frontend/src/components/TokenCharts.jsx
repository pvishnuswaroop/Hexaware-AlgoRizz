import { Bar, BarChart, CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { SERIES, fmtNum } from "../utils/format";
import { UsageBadge } from "./ui";

const axis = { tick: { fontSize: 12, fill: "#475569" }, axisLine: false, tickLine: false };

export function PerRequestChart({ perRequest }) {
  const data = perRequest.map((r) => ({ name: `#${r.request_number}`, Input: r.input_tokens, Output: r.output_tokens }));
  return (
    <div>
      <div className="legend"><span><i style={{ background: SERIES[0] }} />Input tokens</span><span><i style={{ background: SERIES[1] }} />Output tokens</span></div>
      <ResponsiveContainer width="100%" height={210}>
        <BarChart data={data} margin={{ left: -10, top: 8 }}>
          <CartesianGrid stroke="#eef2f7" vertical={false} />
          <XAxis dataKey="name" {...axis} /><YAxis {...axis} />
          <Tooltip cursor={{ fill: "#f1f5f9" }} />
          <Bar isAnimationActive={false} dataKey="Input" stackId="t" fill={SERIES[0]} stroke="#fff" strokeWidth={2} maxBarSize={40} />
          <Bar isAnimationActive={false} dataKey="Output" stackId="t" fill={SERIES[1]} stroke="#fff" strokeWidth={2} radius={[4, 4, 0, 0]} maxBarSize={40} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function TrendChart({ perRequest, budget }) {
  const data = [{ name: "start", Cumulative: 0 }, ...perRequest.map((r) => ({ name: `#${r.request_number}`, Cumulative: r.cumulative_tokens }))];
  return (
    <div>
      <div className="legend"><span><i style={{ background: SERIES[0] }} />Cumulative tokens</span><span><i style={{ background: "#c53030" }} />Budget</span><span><i style={{ background: "#b7791f" }} />70% warning</span></div>
      <ResponsiveContainer width="100%" height={210}>
        <LineChart data={data} margin={{ left: -4, top: 8, right: 12 }}>
          <CartesianGrid stroke="#eef2f7" vertical={false} />
          <XAxis dataKey="name" {...axis} /><YAxis {...axis} domain={[0, Math.max(budget, ...data.map((d) => d.Cumulative))]} />
          <Tooltip />
          <ReferenceLine y={budget} stroke="#c53030" strokeDasharray="4 4" />
          <ReferenceLine y={Math.round(budget * 0.7)} stroke="#b7791f" strokeDasharray="4 4" />
          <Line isAnimationActive={false} type="monotone" dataKey="Cumulative" stroke={SERIES[0]} strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function RequestTable({ perRequest }) {
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>#</th><th>Time</th><th className="num">Input</th><th className="num">Output</th><th className="num">Total</th><th className="num">Remaining</th><th>Count type</th><th>Context optimisation</th></tr></thead>
        <tbody>
          {perRequest.length === 0 && <tr><td colSpan={8} className="empty">No AI requests yet.</td></tr>}
          {perRequest.map((r) => {
            const o = r.optimization || {};
            return (
              <tr key={r.request_number}>
                <td>{r.request_number}</td>
                <td className="small">{r.timestamp ? new Date(r.timestamp).toLocaleTimeString() : "-"}</td>
                <td className="num">{fmtNum(r.input_tokens)}</td><td className="num">{fmtNum(r.output_tokens)}</td>
                <td className="num"><strong>{fmtNum(r.total_tokens)}</strong></td><td className="num">{fmtNum(r.remaining_tokens)}</td>
                <td><UsageBadge source={r.usage_source} estimated={r.is_estimated} /></td>
                <td className="small muted">
                  {o.cache_hit ? `Served from cache (same as request #${o.cached_from_request})` : (
                    <>
                      {o.system_prompt_reused ? "system prompt reused; " : "first request; "}
                      {o.history_turns_summarized ? `${o.history_turns_summarized} older turn(s) summarised; ` : ""}
                      {o.code_included ? "code included" : `code omitted (${o.code_omitted_reason || "n/a"})`}
                      {o.estimated_tokens_saved ? `; ~${fmtNum(o.estimated_tokens_saved)} tokens saved` : ""}
                    </>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
