import { api, logout, session, LOGIN_URL } from "./api.js";
import { mountHeader } from "../components/header.js";
import { mountFilterBar } from "../components/filter-bar.js";
import { mountActivityTable } from "../components/activity-table.js";
import { mountAddForm } from "../components/add-form.js";

if (!session.token) {
  location.replace(LOGIN_URL);
} else {
  init();
}

function init() {
  let seq = 0; // abaikan respons lama kalau filter berubah cepat

  async function load() {
    const mine = ++seq;
    table.loading();
    try {
      const { data, summary } = await api("/activities?" + filters.query());
      if (mine === seq) table.show(data, summary);
    } catch (err) {
      if (mine === seq) table.error(err.message);
    }
  }

  async function toggle(id, status) {
    try { await api("/activities/" + id, { method: "PATCH", body: JSON.stringify({ status }) }); }
    catch (err) { alert(err.message); }
    load();
  }

  mountHeader(document.querySelector("#header-root"), { userName: session.userName, onLogout: logout });
  mountAddForm(document.querySelector("#add-form-root"), { onCreated: load });
  const filters = mountFilterBar(document.querySelector("#filter-root"), { onChange: load });
  const table = mountActivityTable(document.querySelector("#table-root"), { onToggle: toggle, onRetry: load });
  load();
}
