export function mountFilterBar(root, { onChange }) {
  root.innerHTML = `<form class="row">
    <label>Cari entitas <input name="search" placeholder="mis. melati"></label>
    <label>Segmen <select name="segment"><option value="">Semua</option><option>B2G</option><option>B2B</option></select></label>
    <label>Status <select name="status"><option value="">Semua</option><option>NOT_VISITED</option><option>VISITED</option></select></label>
    <label>Dari <input type="date" name="from"></label>
    <label>Sampai <input type="date" name="to"></label>
    <button type="button" class="ghost" data-reset>Reset</button></form>`;
  const form = root.querySelector("form");
  let timer;
  form.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(onChange, 300); });
  form.addEventListener("submit", (e) => e.preventDefault());
  form.querySelector("[data-reset]").onclick = () => { form.reset(); onChange(); };
  return {
    query() {
      const p = new URLSearchParams();
      new FormData(form).forEach((v, k) => { if (v) p.set(k, v); });
      return p.toString();
    },
  };
}
