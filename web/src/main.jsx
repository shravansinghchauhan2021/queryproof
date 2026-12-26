import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import embed from "vega-embed";
import "./style.css";

const show = (v) => v === null ? "–" : typeof v === "number" ? v.toLocaleString("en-US", { maximumFractionDigits: 2 }) : String(v).replace("T00:00:00", "");

function Chart({ r }) {
  const el = useRef(null);
  useEffect(() => {
    const at = (c) => r.columns.indexOf(c);
    const values = r.rows.map((row) => ({ x: show(row[at(r.x)]), y: row[at(r.y)] }));
    const dates = r.chart === "line" && values.every((v) => /^\d{4}-\d{2}-\d{2}/.test(v.x));
    const view = embed(el.current, {
      width: "container", height: 260, data: { values },
      mark: r.chart === "line" ? { type: "line", point: true, color: "#0b6e6e" } : { type: "bar", color: "#0b6e6e" },
      encoding: { x: { field: "x", type: dates ? "temporal" : "nominal", title: r.x, sort: null }, y: { field: "y", type: "quantitative", title: r.y }, tooltip: [{ field: "x", title: r.x }, { field: "y", type: "quantitative", title: r.y, format: ",.2f" }] },
      config: { view: { stroke: null }, font: "inherit" },
    }, { actions: false });
    return () => { view.then((v) => v.finalize()).catch(() => {}); };
  }, [r]);
  return <div className="chart" ref={el} role="img" aria-label={`${r.y} by ${r.x}`} />;
}

const LABEL = { clarify: "Needs one detail from you", refuse: "This data cannot answer that", error: "No reliable answer" };

function App() {
  const [q, setQ] = useState(""), [r, setR] = useState(null), [busy, setBusy] = useState(false), [err, setErr] = useState(""), [ex, setEx] = useState([]);
  useEffect(() => { fetch("/api/examples").then((x) => x.json()).then(setEx).catch(() => {}); }, []);
  async function ask(text) {
    if (text.trim().length < 3 || busy) return;
    setQ(text); setBusy(true); setErr(""); setR(null);
    try {
      const x = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: text }) });
      const d = await x.json();
      if (!x.ok) throw new Error(typeof d.detail === "string" ? d.detail : "Please check the question and try again.");
      setR(d);
    } catch (e) { setErr(e.message); }
    setBusy(false);
  }
  return <main>
    <h1>QueryProof</h1>
    <p className="sub">Ask about 100,000 real marketplace orders from Brazil, 2016 to 2018. Every answer shows the query behind it.</p>
    <form onSubmit={(e) => { e.preventDefault(); ask(q); }}>
      <label htmlFor="q">Your question</label>
      <div className="row"><input id="q" value={q} maxLength={400} onChange={(e) => setQ(e.target.value)} /><button disabled={busy}>{busy ? "Checking…" : "Ask"}</button></div>
    </form>
    {!r && !busy && <ul className="examples">{ex.map((t) => <li key={t}><button onClick={() => ask(t)}>{t}</button></li>)}</ul>}
    <div aria-live="polite">
      {err && <p className="error">{err}</p>}
      {r && <article>
        {LABEL[r.decision] && <h2>{LABEL[r.decision]}</h2>}
        <p className="answer">{r.answer}</p>
        {r.chart !== "none" && r.rows.length > 1 && <Chart r={r} />}
        {r.rows.length > 0 && <div className="scroll"><table><thead><tr>{r.columns.map((c, i) => <th key={i}>{c}</th>)}</tr></thead>
          <tbody>{r.rows.map((x, i) => <tr key={i}>{x.map((v, j) => <td key={j} className={typeof v === "number" ? "num" : ""}>{show(v)}</td>)}</tr>)}</tbody></table></div>}
        {r.truncated && <p>Only the first {r.rows.length} rows are shown.</p>}
        {r.sql && <details open><summary>Query that produced this</summary><pre>{r.sql}</pre></details>}
        {r.assumptions.length > 0 && <details><summary>Assumptions made ({r.assumptions.length})</summary><ul>{r.assumptions.map((a, i) => <li key={i}>{a}</li>)}</ul></details>}
        {r.repairs.length > 0 && <details><summary>Mistakes caught and fixed ({r.repairs.length})</summary><ul>{r.repairs.map((a, i) => <li key={i}>{a.problem}</li>)}</ul></details>}
        <p className="meta">{r.cached ? "Saved answer" : `${(r.latency_ms / 1000).toFixed(1)} s, $${r.cost_usd.toFixed(4)}`}</p>
      </article>}
    </div>
    <footer>Data: <a href="https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce">Brazilian E-Commerce Public Dataset by Olist</a>, CC BY-NC-SA 4.0.</footer>
  </main>;
}
createRoot(document.getElementById("root")).render(<App />);
