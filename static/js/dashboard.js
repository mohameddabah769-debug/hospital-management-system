// Dashboard: one call to GET /api/dashboard/summary, then draw cards, tables and charts.
(async function () {
  const res = await api("/api/dashboard/summary");
  const err = document.getElementById("dashError");
  if (!res.ok) { show(err, res.error); return; }
  const d = res.data;
  document.getElementById("queueSource").textContent = "Queue figures: " + d.queue_source + ".";
  const q = d.queue;
  if (q) {
    document.getElementById("sRho").textContent = fmt(q.utilization * 100, 1) + " %";
    document.getElementById("sWq").textContent = fmt(q.Wq_minutes, 2) + " min";
    document.querySelector("#queueSummary tbody").innerHTML =
      "<tr><td>Arrival rate (lambda)</td><td>" + fmt(q.arrival_rate) + " /h</td></tr>" +
      "<tr><td>Service rate (mu)</td><td>" + fmt(q.service_rate) + " /h</td></tr>" +
      "<tr><td>Servers (c)</td><td>" + q.servers + "</td></tr>" +
      "<tr><td>L / Lq</td><td>" + fmt(q.L, 3) + " / " + fmt(q.Lq, 3) + "</td></tr>" +
      "<tr><td>W</td><td>" + fmt(q.W_minutes, 2) + " min</td></tr>" +
      "<tr><td>Probability of waiting</td><td>" + fmt(q.prob_wait * 100, 1) + " %</td></tr>";
  }
  document.getElementById("sMeds").textContent = d.medicine_count;
  document.getElementById("sReorder").textContent = d.reorder_count;
  document.querySelector("#historySummary tbody").innerHTML =
    "<tr><td>Queue calculations</td><td>" + d.queue_calculations + "</td></tr>" +
    "<tr><td>Inventory calculations</td><td>" + d.inventory_calculations + "</td></tr>" +
    "<tr><td>Medicines in database</td><td>" + d.medicine_count + "</td></tr>";

  const stable = d.queue_compare.filter(function (r) { return r.stable; });
  drawChart("waitChart", { type: "bar", data: {
    labels: stable.map(function (r) { return r.servers + " servers"; }),
    datasets: [{ label: "Wq (minutes)", backgroundColor: COLORS.teal, data: stable.map(function (r) { return r.Wq_minutes; }) }] },
    options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true } } } });

  drawChart("stockChart", { type: "bar", data: {
    labels: d.medicines.map(function (m) { return m.name; }),
    datasets: [
      { label: "On hand", backgroundColor: COLORS.teal, data: d.medicines.map(function (m) { return m.quantity_on_hand; }) },
      { label: "Reorder point (ROP)", backgroundColor: COLORS.amber, data: d.medicines.map(function (m) { return m.rop; }) }] },
    options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true } } } });

  document.querySelector("#medTable tbody").innerHTML = d.medicines.map(function (m) {
    return "<tr><td>" + esc(m.name) + "</td><td>" + fmt(m.eoq, 1) + "</td><td>" + fmt(m.rop, 1) + "</td><td>" +
      fmt(m.quantity_on_hand, 0) + "</td><td>" + badge(m.status === "OK", "OK", "Reorder now") + "</td></tr>";
  }).join("");
})();
