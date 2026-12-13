import { esc } from "../js/utils.js";

export function mountHeader(root, { userName, onLogout }) {
  root.innerHTML = `<header><h1>Visit Flow</h1>
    <div><span>${esc(userName || "")}</span> <button class="ghost" id="logout">Keluar</button></div></header>`;
  root.querySelector("#logout").onclick = onLogout;
}
