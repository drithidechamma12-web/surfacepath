const API_BASE = "/api/v1";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

function getToken(): string | null {
  return localStorage.getItem("sp_token");
}

export async function api<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      detail = data.detail || detail;
    } catch {
      /* ignore */
    }
    throw new ApiError(res.status, typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  if (res.status === 204) return undefined as T;
  const ctype = res.headers.get("content-type") || "";
  if (ctype.includes("application/pdf")) {
    return (await res.blob()) as T;
  }
  return (await res.json()) as T;
}

export type User = {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  created_at: string;
};

export type Scan = {
  id: number;
  user_id: number;
  target: string;
  profile: string;
  status: string;
  progress: number;
  error_message: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
};

export type Service = {
  id: number;
  asset_id: number;
  port: number;
  protocol: string;
  service_name: string | null;
  product: string | null;
  version: string | null;
  state: string;
};

export type Asset = {
  id: number;
  scan_id: number;
  ip_address: string;
  hostname: string | null;
  mac_address: string | null;
  created_at: string;
  services: Service[];
};

export type Finding = {
  id: number;
  asset_id: number;
  service_id: number | null;
  title: string;
  description: string | null;
  severity: string;
  evidence: string | null;
  confidence: string | null;
  recommendation: string | null;
  source: string | null;
  cve_id: string | null;
  references_json: string | null;
  created_at: string;
};

export type GraphPayload = {
  nodes: { id: string; label: string; kind: string }[];
  edges: { source: string; target: string; label: string; assumption: string }[];
  paths: { node_ids: string[]; assumption: string }[];
  disclaimer: string;
};
