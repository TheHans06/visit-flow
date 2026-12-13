export const LOGIN_URL = "/pages/login.html";
export const DASHBOARD_URL = "/pages/dashboard.html";

export const session = {
  get token() { return sessionStorage.getItem("vf_token"); },
  get userName() { return sessionStorage.getItem("vf_user"); },
  save(token, name) { sessionStorage.setItem("vf_token", token); sessionStorage.setItem("vf_user", name); },
  clear() { sessionStorage.clear(); },
};

export function logout() {
  session.clear();
  location.href = LOGIN_URL;
}

export async function api(path, options = {}) {
  const res = await fetch("/api" + path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(session.token ? { Authorization: "Bearer " + session.token } : {}),
    },
  });
  let body = {};
  try { body = await res.json(); } catch {}
  if (res.status === 401 && path !== "/auth/login") logout();
  if (!res.ok) {
    const e = new Error(body.error || "Terjadi kesalahan pada server.");
    e.fields = body.fields || {};
    throw e;
  }
  return body;
}
