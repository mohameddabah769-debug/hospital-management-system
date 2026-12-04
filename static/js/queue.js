// Queue page: calls POST /api/queue/calculate and POST /api/queue/compare.
function readRates() {
  return {
    arrival_rate: document.getElementById("lambda").value,
    service_rate: document.getElementById("mu").value,
  };
}

document.getElementById("queueForm").addEventListener("submit", async function (e) {
  e.preventDefault();
  const err = document.getElementById("queueError");
  const out = document.getElementById("queueResults");
  hide(err); hide(out);
  const body = readRates();
  body.servers = document.getElementById("servers").value;
  const res = await api("/api/queue/calculate", "POST", body);
  if (!res.ok) { show(err, res.error); return; }
  const r = res.data;
  document.getElementById("rRho").textContent = fmt(r.utilization * 100, 1) + " %";
  document.getElementById("rP0").textContent = fmt(r.p0, 4);
  document.getElementById("rL").textContent = fmt(r.L, 3);
  document.getElementById("rLq").textContent = fmt(r.Lq, 3);
  document.getElementById("rW").textContent = fmt(r.W_minutes, 2) + " min";
  document.getElementById("rWq").textContent = fmt(r.Wq_minutes, 2) + " min";
  document.getElementById("rExtra").textContent =
    "Probability a patient has to wait (Erlang C): " + fmt(r.prob_wait * 100, 1) + " %. " +
    "W = " + fmt(r.W_hours, 4) + " h, Wq = " + fmt(r.Wq_hours, 4) + " h.";
  show(out);
});

document.getElementById("compareForm").addEventListener("submit", async function (e) {
  e.preventDefault();
  const err = document.getElementById("compareError");
  const out = document.getElementById("compareResults");
  hide(err); hide(out);
  const list = document.getElementById("compareList").value.split(",")
    .map(function (s) { return s.trim(); }).filter(function (s) { return s !== ""; });
  const body = readRates();
  body.servers = list;
  const res = await api("/api/queue/compare", "POST", body);
  if (!res.ok) { show(err, res.error); return; }
  const rows = res.data.results;
  const tbody = document.querySelector("#compareTable tbody");
  tbody.innerHTML = rows.map(function (r) {
    if (!r.stable) {
      return "<tr><td>" + r.servers + "</td><td>" + fmt(r.utilization, 3) + "</td><td colspan='5'>-</td><td>" + badge(false, "", "Unstable") + "</td></tr>";
    }
    return "<tr><td>" + r.servers + "</td><td>" + fmt(r.utilization, 3) + "</td><td>" + fmt(r.p0, 4) +
      "</td><td>" + fmt(r.L, 3) + "</td><td>" + fmt(r.Lq, 3) + "</td><td>" + fmt(r.W_minutes, 2) +
      "</td><td>" + fmt(r.Wq_minutes, 2) + "</td><td>" + badge(true, "Stable", "") + "</td></tr>";
  }).join("");
  const labels = rows.map(function (r) { return r.servers + " servers"; });
  drawChart("cmpWaitChart", { type: "bar", data: { labels: labels, datasets: [{
    label: "Wq (minutes)", backgroundColor: COLORS.teal,
    data: rows.map(function (r) { return r.stable ? r.Wq_minutes : null; }) }] },
    options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true } } } });
  drawChart("cmpRhoChart", { type: "bar", data: { labels: labels, datasets: [{
    label: "Utilization (rho)", backgroundColor: rows.map(function (r) { return r.stable ? COLORS.light : COLORS.red; }),
    data: rows.map(function (r) { return r.utilization; }) }] },
    options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true } } } });
  show(out);
});
