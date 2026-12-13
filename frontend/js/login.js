import { api, session, DASHBOARD_URL } from "./api.js";

if (session.token) location.replace(DASHBOARD_URL);

document.querySelector("#loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errEl = document.querySelector("#loginErr");
  errEl.textContent = "";
  try {
    const r = await api("/auth/login", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(e.target))) });
    session.save(r.token, r.user.name);
    location.href = DASHBOARD_URL;
  } catch (err) {
    errEl.textContent = err.message;
  }
});
