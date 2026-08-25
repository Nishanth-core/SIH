// API service layer — swap these stubs for real fetch/WebSocket calls when backend is ready.
// All URLs are read from environment variables.

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const WS_URL   = import.meta.env.VITE_WS_URL  ?? "ws://localhost:8000";

// ── Auth ────────────────────────────────────────────────────────────────────
export async function login(email: string, password: string) {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error("Login failed");
  return res.json(); // { access_token, token_type }
}

export async function register(name: string, email: string, password: string) {
  const res = await fetch(`${BASE_URL}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password }),
  });
  if (!res.ok) throw new Error("Registration failed");
  return res.json();
}

// ── Interview ────────────────────────────────────────────────────────────────
export async function startInterview(payload: {
  topic: string;
  difficulty: string;
  type: string;
  duration_minutes: number;
}) {
  const token = localStorage.getItem("vb_token");
  const res = await fetch(`${BASE_URL}/interview/start`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to start interview");
  return res.json(); // { interview_id }
}

export function connectInterviewSocket(
  interviewId: string,
  handlers: {
    onMessage: (data: unknown) => void;
    onOpen?: () => void;
    onClose?: () => void;
    onError?: (e: Event) => void;
  }
): WebSocket {
  const ws = new WebSocket(`${WS_URL}/ws/interview/${interviewId}`);
  ws.onopen    = () => handlers.onOpen?.();
  ws.onclose   = () => handlers.onClose?.();
  ws.onerror   = (e) => handlers.onError?.(e);
  ws.onmessage = (e) => handlers.onMessage(JSON.parse(e.data));
  return ws;
}

export async function endInterview(interviewId: string) {
  const token = localStorage.getItem("vb_token");
  const res = await fetch(`${BASE_URL}/interview/end/interview/${interviewId}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error("Failed to end interview");
  return res.json();
}

// ── History ──────────────────────────────────────────────────────────────────
export async function getHistory() {
  const token = localStorage.getItem("vb_token");
  const res = await fetch(`${BASE_URL}/history`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error("Failed to fetch history");
  return res.json();
}

export async function getReport(interviewId: string) {
  const token = localStorage.getItem("vb_token");
  const res = await fetch(`${BASE_URL}/report/${interviewId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error("Failed to fetch report");
  return res.json();
}
