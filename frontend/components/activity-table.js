import { esc } from "../js/utils.js";

export function mountActivityTable(root, { onToggle, onRetry }) {
  root.innerHTML = `<p class="hint" data-summary></p><div data-state></div>
    <table hidden><thead><tr><th>Entitas</th><th>Segmen</th><th>Wilayah</th><th>Tanggal</th><th>Sales</th><th>Status</th><th></th></tr></thead>
    <tbody></tbody></table>`;
  const summary = root.querySelector("[data-summary]");
  const state = root.querySelector("[data-state]");
  const table = root.querySelector("table");
  const tbody = root.querySelector("tbody");

  root.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-id]");
    if (b) { b.disabled = true; onToggle(b.dataset.id, b.dataset.to); }
  });

  return {
    loading() {
      table.hidden = true; summary.textContent = "";
      state.innerHTML = '<div class="loading">Memuat data…</div>';
    },
    error(message) {
      state.innerHTML = `<div class="empty error">${esc(message)} <button id="retry">Coba lagi</button></div>`;
      state.querySelector("#retry").onclick = onRetry;
    },
    show(data, s) {
      summary.textContent = `Total ${s.total} · VISITED ${s.VISITED} · NOT_VISITED ${s.NOT_VISITED}`;
      if (!data.length) {
        state.innerHTML = '<div class="empty">Tidak ada kunjungan yang cocok dengan filter. Coba ubah atau reset filter.</div>';
        return;
      }
      state.innerHTML = "";
      tbody.innerHTML = data.map((a) => {
        const next = a.status === "VISITED" ? "NOT_VISITED" : "VISITED";
        return `<tr><td>${esc(a.entityName)} <small class="hint">(${esc(a.entityType)})</small></td>
          <td>${a.segment}</td><td>${esc(a.region)}</td><td>${a.visitDate}</td><td>${esc(a.salesName)}</td>
          <td><span class="badge ${a.status}">${a.status}</span></td>
          <td><button data-id="${a.id}" data-to="${next}">Tandai ${next}</button></td></tr>`;
      }).join("");
      table.hidden = false;
    },
  };
}
