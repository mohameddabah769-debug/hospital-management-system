// Shared helpers used by every page.
document.getElementById("menuToggle").addEventListener("click", function () {
  document.getElementById("sidebar").classList.toggle("open");
});

// Call the API. Always resolves to {ok, data, error}.
async function api(url, method, body) {
  try {
    const options = { method: method || "GET", headers: { "Content-Type": "application/json" } };
    if (body !== undefined) options.body = JSON.stringify(body);
    const response = await fetch(url, options);
    const json = await response.json();
    if (json.success) return { ok: true, data: json.data };
    return { ok: false, error: json.error || "Request failed." };
  } catch (e) {
    return { ok: false, error: "Could not reach the server. Is it running?" };
  }
}

function fmt(n, digits) {
  return Number(n).toLocaleString(undefined, { minimumFractionDigits: digits === undefined ? 2 : digits, maximumFractionDigits: digits === undefined ? 2 : digits });
}
function show(el, text) { if (text !== undefined) el.textContent = text; el.classList.remove("hidden"); }
function hide(el) { el.classList.add("hidden"); }
function badge(ok, goodText, badText) {
  return '<span class="badge ' + (ok ? "ok" : "bad") + '">' + (ok ? goodText : badText) + "</span>";
}
function esc(s) { const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

// Draw (or redraw) a chart on a canvas.
const _charts = {};
function drawChart(canvasId, config) {
  if (_charts[canvasId]) _charts[canvasId].destroy();
  _charts[canvasId] = new Chart(document.getElementById(canvasId), config);
}
const COLORS = { teal: "#0e7c86", light: "#7fd0d6", red: "#c0392b", amber: "#e0a030" };
