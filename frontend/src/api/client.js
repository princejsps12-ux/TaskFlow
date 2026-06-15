// Thin API client for the TaskFlow backend.
// Handles JWT storage, attaches the access token, and transparently refreshes
// it once on a 401 before giving up.

const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

const STORAGE_KEY = "taskflow.tokens";

export function getTokens() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || null;
  } catch {
    return null;
  }
}

export function setTokens(tokens) {
  if (tokens) localStorage.setItem(STORAGE_KEY, JSON.stringify(tokens));
  else localStorage.removeItem(STORAGE_KEY);
}

export function isAuthenticated() {
  return Boolean(getTokens()?.access);
}

async function request(path, { method = "GET", body, auth = true, _retried = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  const tokens = getTokens();
  if (auth && tokens?.access) headers.Authorization = `Bearer ${tokens.access}`;

  const res = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  // Try a single refresh-and-retry if the access token expired.
  if (res.status === 401 && auth && !_retried && tokens?.refresh) {
    const refreshed = await tryRefresh(tokens.refresh);
    if (refreshed) return request(path, { method, body, auth, _retried: true });
  }

  if (res.status === 204) return null;

  let data = null;
  try {
    data = await res.json();
  } catch {
    /* empty / non-JSON body */
  }

  if (!res.ok) {
    throw new ApiError(res.status, data);
  }
  return data;
}

async function tryRefresh(refresh) {
  try {
    const res = await fetch(`${API_URL}/api/auth/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!res.ok) {
      setTokens(null);
      return false;
    }
    const data = await res.json();
    setTokens({ ...getTokens(), access: data.access });
    return true;
  } catch {
    return false;
  }
}

export class ApiError extends Error {
  constructor(status, data) {
    super(`Request failed (${status})`);
    this.status = status;
    this.data = data;
  }

  // Flatten DRF's { field: ["msg"], ... } error shape into one readable string.
  get readable() {
    const d = this.data;
    if (!d) return this.message;
    if (typeof d === "string") return d;
    if (d.detail) return d.detail;
    return Object.entries(d)
      .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(", ") : msgs}`)
      .join(" · ");
  }
}

// ─── Auth ─────────────────────────────────────────────────────────────────
export async function signup(email, password) {
  const data = await request("/api/auth/signup/", {
    method: "POST",
    body: { email, password },
    auth: false,
  });
  setTokens(data.tokens);
  return data.user;
}

export async function login(email, password) {
  const data = await request("/api/auth/login/", {
    method: "POST",
    body: { email, password },
    auth: false,
  });
  setTokens({ access: data.access, refresh: data.refresh });
  return data;
}

export function logout() {
  setTokens(null);
}

// ─── Tasks ──────────────────────────────────────────────────────────────────
export function listTasks({ status, task_type } = {}) {
  const params = new URLSearchParams();
  if (status) params.set("status", status);
  if (task_type) params.set("task_type", task_type);
  const qs = params.toString();
  return request(`/api/tasks/${qs ? `?${qs}` : ""}`);
}

export function createTask({ title, description, task_type }) {
  return request("/api/tasks/", {
    method: "POST",
    body: { title, description, task_type },
  });
}

export function deleteTask(id) {
  return request(`/api/tasks/${id}/`, { method: "DELETE" });
}

export function getStats() {
  return request("/api/tasks/stats/");
}
