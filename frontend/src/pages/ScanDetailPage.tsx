import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, type Asset, type Finding, type Scan } from "../api/client";
import { Alert } from "../components/Alert";
import { StatusBadge } from "../components/StatusBadge";

export function ScanDetailPage() {
  const { id } = useParams();
  const scanId = Number(id);
  const [scan, setScan] = useState<Scan | null>(null);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [sev, setSev] = useState("all");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let alive = true;
    async function load() {
      try {
        const s = await api<Scan>(`/scans/${scanId}`);
        if (!alive) return;
        setScan(s);
        if (s.status === "completed" || s.status === "failed" || s.status === "cancelled") {
          const [a, f] = await Promise.all([
            api<Asset[]>(`/scans/${scanId}/assets`),
            api<Finding[]>(`/scans/${scanId}/findings`),
          ]);
          if (!alive) return;
          setAssets(a);
          setFindings(f);
        }
      } catch (e) {
        if (alive) setError(e instanceof Error ? e.message : "Failed to load");
      }
    }
    load();
    const t = setInterval(load, 2000);
    return () => {
      alive = false;
      clearInterval(t);
    };
  }, [scanId]);

  const filtered = useMemo(() => {
    if (sev === "all") return findings;
    return findings.filter((f) => f.severity === sev);
  }, [findings, sev]);

  async function cancel() {
    setBusy(true);
    try {
      const s = await api<Scan>(`/scans/${scanId}/cancel`, { method: "POST" });
      setScan(s);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Cancel failed");
    } finally {
      setBusy(false);
    }
  }

  async function downloadReport() {
    setBusy(true);
    setError(null);
    try {
      const blob = await api<Blob>(`/scans/${scanId}/report`);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `scan_${scanId}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Report failed");
    } finally {
      setBusy(false);
    }
  }

  if (!scan && !error) return <div className="empty">Loading scan…</div>;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Scan #{scanId}</h1>
          <p className="muted">
            Target <code>{scan?.target}</code> · profile {scan?.profile}
          </p>
        </div>
        <div className="actions">
          {(scan?.status === "pending" || scan?.status === "running") && (
            <button className="btn secondary" disabled={busy} onClick={cancel}>
              Cancel
            </button>
          )}
          <Link className="btn secondary" to={`/scans/${scanId}/graph`}>
            Graph
          </Link>
          <button className="btn" disabled={busy || scan?.status !== "completed"} onClick={downloadReport}>
            Download PDF
          </button>
        </div>
      </div>
      {error && <Alert>{error}</Alert>}
      {scan && (
        <div className="panel">
          <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
            <StatusBadge status={scan.status} />
            <span className="muted">{scan.progress}%</span>
          </div>
          <div className="progress">
            <span style={{ width: `${scan.progress}%` }} />
          </div>
          {scan.error_message && <Alert>{scan.error_message}</Alert>}
          {(scan.status === "pending" || scan.status === "running") && (
            <Alert tone="info">Waiting for worker… keep the scan worker process running.</Alert>
          )}
        </div>
      )}

      <div className="panel">
        <h2 style={{ marginTop: 0 }}>Assets & services</h2>
        {assets.length === 0 ? (
          <div className="empty">No assets yet.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>IP</th>
                  <th>Hostname</th>
                  <th>Services</th>
                </tr>
              </thead>
              <tbody>
                {assets.map((a) => (
                  <tr key={a.id}>
                    <td>
                      <code>{a.ip_address}</code>
                    </td>
                    <td>{a.hostname || "—"}</td>
                    <td>
                      {a.services
                        .map((s) => `${s.port}/${s.protocol} ${s.service_name || ""}`)
                        .join(", ") || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="panel">
        <div className="page-head" style={{ marginBottom: "0.5rem" }}>
          <h2 style={{ margin: 0 }}>Findings</h2>
          <select value={sev} onChange={(e) => setSev(e.target.value)}>
            <option value="all">All severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
            <option value="info">Info</option>
          </select>
        </div>
        {filtered.length === 0 ? (
          <div className="empty">No findings for this filter.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Severity</th>
                  <th>Title</th>
                  <th>Confidence</th>
                  <th>CVE</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((f) => (
                  <tr key={f.id}>
                    <td className={`sev-${f.severity}`}>{f.severity}</td>
                    <td>
                      <div>{f.title}</div>
                      <div className="muted" style={{ fontSize: "0.85rem" }}>
                        {f.evidence}
                      </div>
                    </td>
                    <td>{f.confidence || "—"}</td>
                    <td>{f.cve_id || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
