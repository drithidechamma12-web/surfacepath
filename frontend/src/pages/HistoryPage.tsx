import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Scan } from "../api/client";
import { Alert } from "../components/Alert";
import { StatusBadge } from "../components/StatusBadge";

export function HistoryPage() {
  const [scans, setScans] = useState<Scan[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api<Scan[]>("/scans")
      .then(setScans)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Scan history</h1>
          <p className="muted">All scans for your account.</p>
        </div>
      </div>
      {error && <Alert>{error}</Alert>}
      <div className="panel">
        {loading && <div className="empty">Loading…</div>}
        {!loading && scans.length === 0 && <div className="empty">No history yet.</div>}
        {scans.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Target</th>
                  <th>Profile</th>
                  <th>Status</th>
                  <th>Created</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {scans.map((s) => (
                  <tr key={s.id}>
                    <td>{s.id}</td>
                    <td>
                      <code>{s.target}</code>
                    </td>
                    <td>{s.profile}</td>
                    <td>
                      <StatusBadge status={s.status} />
                    </td>
                    <td>{new Date(s.created_at).toLocaleString()}</td>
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
