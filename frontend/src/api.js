const BASE = "/api";

async function handle(res) {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.message || body.error || `Request failed (${res.status})`);
  }
  return res.json();
}

export const api = {
  health: () => fetch(`${BASE}/health`).then(handle),

  session: () => fetch(`/api/session`).then(handle),

  randomQuestion: (category, options = {}) =>
    fetch(`${BASE}/questions?mode=random${category ? `&category=${encodeURIComponent(category)}` : ""}`, options).then(handle),

  categories: () => fetch(`${BASE}/questions/categories`).then(handle),

  submitAttempt: (payload) =>
    fetch(`${BASE}/attempts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then(handle),

  listAttempts: (userId, options = {}) =>
    fetch(`${BASE}/attempts/${encodeURIComponent(userId)}?limit=50`, options)
      .then(handle)
      .then((data) => (Array.isArray(data) ? data : data.items || [])),

  analytics: (userId, options = {}) => fetch(`${BASE}/analytics/${encodeURIComponent(userId)}`, options).then(handle),

  transcribeWithWhisper: (userId, blob) => {
    const form = new FormData();
    form.append("audio", blob, "clip.webm");
    return fetch(`${BASE}/transcribe`, { method: "POST", body: form }).then(handle);
  },
};
