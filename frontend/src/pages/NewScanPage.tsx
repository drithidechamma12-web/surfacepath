import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, type Scan } from "../api/client";
import { Alert } from "../components/Alert";

export function NewScanPage() {
  const navigate = useNavigate();
  const [target, setTarget] = useState("127.0.0.1");
  const [profile, setProfile] = useState<"quick" | "standard">("quick");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const scan = await api<Scan>("/scans", {
        method: "POST",
        body: JSON.stringify({ target, profile }),
      });
      navigate(`/scans/${scan.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create scan");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>New scan</h1>
          <p className="muted">Only private/lab ranges are accepted by default.</p>
        </div>
      </div>
      <div className="panel">
        {error && <Alert>{error}</Alert>}
        <Alert tone="info">
          Ensure you have authorization for the target. Public internet targets are blocked
          unless policy is changed in server config.
        </Alert>
        <form className="form" onSubmit={onSubmit}>
          <label>
            Target (IP or CIDR)
            <input value={target} onChange={(e) => setTarget(e.target.value)} required />
          </label>
          <label>
            Profile
            <select
              value={profile}
              onChange={(e) => setProfile(e.target.value as "quick" | "standard")}
            >
              <option value="quick">Quick (top 20 ports)</option>
              <option value="standard">Standard (top 100 ports)</option>
            </select>
          </label>
          <button className="btn" type="submit" disabled={busy}>
            {busy ? "Submitting…" : "Start scan"}
          </button>
        </form>
      </div>
    </>
  );
}
