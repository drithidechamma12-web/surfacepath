import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Scan } from "../api/client";
import { Alert } from "../components/Alert";
import { StatusBadge } from "../components/StatusBadge";

export function DashboardPage() {
  const [scans, setScans] = useState<Scan[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api<Scan[]>("/scans")
      .then(setScans)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const completed = scans.filter((s) => s.status === "completed").length;
  const running = scans.filter((s) => s.status === "running" || s.status === "pending").length;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Dashboard</h1>
          <p className="muted">Recent authorized scans and status overview.</p>
        </div>
        <Link className="btn" to="/scans/new">
          New scan
        </Link>
      </div>
      {error && <Alert>{error}</Alert>}
      <div className="grid-stats">
        <div className="stat">
          <span className="muted">Total scans</span>
          <strong>{scans.length}</strong>
        </div>
        <div className="stat">
          <span className="muted">Active</span>
          <strong>{running}</strong>
        </div>
        <div className="stat">
          <span className="muted">Completed</span>
          <strong>{completed}</strong>
        </div>
      </div>
      <div className="panel" style={{ marginTop: "1rem" }}>
        <h2 style={{ marginTop: 0 }}>Recent scans</h2>
        {loading && <div className="empty">Loading…</div>}
        {!loading && scans.length === 0 && (
          <div className="empty">No scans yet. Start with a private/lab target.</div>
        )}
        {scans.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Target</th>
                  <th>Status</th>
                  <th>Progress</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {scans.slice(0, 8).map((s) => (
                  <tr key={s.id}>
                    <td>{s.id}</td>
                    <td>
                      <code>{s.target}</code>
                    </td>
                    <td>
                      <StatusBadge status={s.status} />
                    </td>
                    <td>{s.progress}%</td>
                    <td>
                      <Link to={`/scans/${s.id}`}>Open</Link>
                    </td>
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
