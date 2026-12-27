"use client";
import { useRef, useState } from "react";
import { fetchEventSource } from "@microsoft/fetch-event-source";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Page() {
  const [q, setQ] = useState(""), [answer, setAnswer] = useState(""), [sources, setSources] = useState([]);
  const [open, setOpen] = useState(null), [info, setInfo] = useState(""), [busy, setBusy] = useState(false);
  const ctrl = useRef(null);
  async function ask(e) {
    e.preventDefault();
    ctrl.current?.abort(); ctrl.current = new AbortController();
    setAnswer(""); setSources([]); setOpen(null); setBusy(true);
    const t0 = performance.now(); let ttft = null, score = 0;
    try {
      await fetchEventSource(`${API}/api/v1/chat/stream`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }), signal: ctrl.current.signal, openWhenHidden: true,
        onmessage(m) {
          if (!m.data) return;
          const d = JSON.parse(m.data);
          if (d.type === "token") { ttft ??= Math.round(performance.now() - t0); setAnswer(a => a + d.content); }
          if (d.type === "sources") { setSources(d.citations); score = d.citations.reduce((a, s) => a + s.score, 0) / (d.citations.length || 1); }
          if (d.type === "status" || d.type === "error") setInfo(d.message);
          if (d.type === "done") setInfo(`Premier token ${ttft} ms, total ${d.latency_ms} ms, confiance ${Math.round(score * 100)} %`);
        },
        onerror(err) { throw err; },
      });
    } catch { setInfo("Connexion au serveur impossible. Vérifiez que l’API est démarrée."); }
    setBusy(false);
  }
  return (
    <main>
      <h1>FinSight</h1>
      <p>Interrogez des rapports annuels et vérifiez chaque réponse à la page près.</p>
      <form onSubmit={ask}>
        <input aria-label="Question" value={q} onChange={e => setQ(e.target.value)} minLength={3} required placeholder="What was AMD’s revenue in FY2022?" />
        {busy ? <button type="button" onClick={() => { ctrl.current.abort(); setBusy(false); setInfo("Arrêté"); }}>Arrêter</button> : <button>Demander</button>}
      </form>
      <p role="status">{info}</p>
      <article>{answer}</article>
      {sources.map((s, i) => <button className="cite" key={i} onClick={() => setOpen(s)}>[{i + 1}] {s.doc}, page {s.page + 1}</button>)}
      {open && <aside><button onClick={() => setOpen(null)}>Fermer</button><h2>{open.doc}, page {open.page + 1}</h2><p>Score {open.score}</p><pre>{open.text}</pre></aside>}
    </main>
  );
}
