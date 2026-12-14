import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, type GraphPayload } from "../api/client";
import { Alert } from "../components/Alert";

export function GraphPage() {
  const { id } = useParams();
  const scanId = Number(id);
  const [graph, setGraph] = useState<GraphPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<GraphPayload>(`/scans/${scanId}/graph`)
      .then(setGraph)
      .catch((e) => setError(e.message));
  }, [scanId]);

  const positions = useMemo(() => {
    const map = new Map<string, { x: number; y: number }>();
    if (!graph) return map;
    const width = 900;
    const height = 420;
    graph.nodes.forEach((n) => {
      if (n.kind === "attacker") {
        map.set(n.id, { x: 80, y: height / 2 });
      } else {
        const t = graph.nodes.filter((x) => x.kind !== "attacker").length || 1;
        const idx = graph.nodes.filter((x) => x.kind !== "attacker").indexOf(n);
        const angle = (Math.PI * 1.2 * idx) / Math.max(t, 1) - Math.PI * 0.6;
        map.set(n.id, {
          x: width * 0.55 + Math.cos(angle) * 220,
          y: height / 2 + Math.sin(angle) * 140,
        });
      }
    });
    return map;
  }, [graph]);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Attack path graph</h1>
          <p className="muted">Heuristic relationships — not confirmed exploit chains.</p>
        </div>
        <Link className="btn secondary" to={`/scans/${scanId}`}>
          Back to scan
        </Link>
      </div>
      {error && <Alert>{error}</Alert>}
      <div className="panel">
        {!graph && !error && <div className="empty">Loading graph…</div>}
        {graph && graph.nodes.length === 0 && (
          <div className="empty">No graph snapshot yet. Wait for scan completion.</div>
        )}
        {graph && graph.nodes.length > 0 && (
          <>
            <Alert tone="info">{graph.disclaimer}</Alert>
            <div className="graph-canvas">
              {graph.edges.map((e, i) => {
                const a = positions.get(e.source);
                const b = positions.get(e.target);
                if (!a || !b) return null;
                const dx = b.x - a.x;
                const dy = b.y - a.y;
                const len = Math.sqrt(dx * dx + dy * dy);
                const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
                return (
                  <div
                    key={i}
                    className="graph-edge"
                    style={{
                      left: a.x,
                      top: a.y,
                      width: len,
                      transform: `rotate(${angle}deg)`,
                    }}
                  />
                );
              })}
              {graph.nodes.map((n) => {
                const p = positions.get(n.id);
                if (!p) return null;
                return (
                  <div
                    key={n.id}
                    className={`graph-node ${n.kind === "attacker" ? "attacker" : ""}`}
                    style={{ left: p.x, top: p.y }}
                    title={n.label}
                  >
                    {n.label}
                  </div>
                );
              })}
            </div>
            <h3>Possible paths</h3>
            {graph.paths.length === 0 ? (
              <div className="empty">No paths from assumed attacker entry.</div>
            ) : (
              <ul>
                {graph.paths.map((p, i) => (
                  <li key={i}>
                    <code>{p.node_ids.join(" → ")}</code>
                    <div className="muted">{p.assumption}</div>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>
    </>
  );
}
