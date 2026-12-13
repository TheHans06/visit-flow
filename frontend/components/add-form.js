import { api } from "../js/api.js";
import { esc } from "../js/utils.js";

export function mountAddForm(root, { onCreated }) {
  root.innerHTML = `<h2>Tambah rencana kunjungan</h2>
    <form class="row" novalidate>
      <label>Segmen
        <select name="segment"><option value="">Pilih segmen</option><option>B2G</option><option>B2B</option></select>
        <small class="error" data-f="segment"></small></label>
      <label>Entitas
        <select name="entityId" disabled><option value="">Pilih segmen dulu</option></select>
        <small class="error" data-f="entityId"></small></label>
      <label>Tanggal kunjungan
        <input type="date" name="visitDate"><small class="error" data-f="visitDate"></small></label>
      <button class="primary">Tambah</button>
    </form>
    <p class="error" data-general></p>`;
  const form = root.querySelector("form");
  const general = root.querySelector("[data-general]");

  const setErrors = (fields = {}) =>
    form.querySelectorAll("[data-f]").forEach((el) => (el.textContent = fields[el.dataset.f] || ""));

  async function loadEntities() {
    const select = form.entityId, segment = form.segment.value;
    select.innerHTML = '<option value="">Pilih segmen dulu</option>';
    select.disabled = true;
    if (!segment) return;
    select.innerHTML = '<option value="">Memuat…</option>';
    try {
      const r = await api("/entities?segment=" + segment);
      select.innerHTML = '<option value="">Pilih entitas</option>' +
        r.data.map((x) => `<option value="${esc(x.id)}">${esc(x.name)} (${esc(x.type)}) – ${esc(x.region)}</option>`).join("");
      select.disabled = false;
    } catch (err) {
      select.innerHTML = `<option value="">${esc(err.message)}</option>`;
    }
  }

  form.segment.addEventListener("change", loadEntities);
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    setErrors(); general.textContent = "";
    try {
      await api("/activities", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(form))) });
      form.reset(); loadEntities();
      onCreated();
    } catch (err) {
      setErrors(err.fields); general.textContent = err.message;
    }
  });
}
