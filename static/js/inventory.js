// Inventory page: POST /api/inventory/calculate, GET and POST /api/medicines.
function readInventoryInputs() {
  return {
    medicine_name: document.getElementById("name").value,
    annual_demand: document.getElementById("D").value,
    ordering_cost: document.getElementById("S").value,
    holding_cost: document.getElementById("H").value,
    daily_demand: document.getElementById("d").value,
    lead_time: document.getElementById("L").value,
  };
}

function clearMessages() {
  hide(document.getElementById("invError"));
  hide(document.getElementById("invOk"));
}

async function loadMedicines() {
  const res = await api("/api/medicines");
  const tbody = document.querySelector("#medTable tbody");
  if (!res.ok) { tbody.innerHTML = "<tr><td colspan='11'>" + esc(res.error) + "</td></tr>"; return; }
  tbody.innerHTML = res.data.medicines.map(function (m) {
    return "<tr><td>" + esc(m.name) + "</td><td>" + fmt(m.annual_demand, 0) + "</td><td>" + fmt(m.ordering_cost) +
      "</td><td>" + fmt(m.holding_cost) + "</td><td>" + fmt(m.daily_demand) + "</td><td>" + fmt(m.lead_time, 0) +
      "</td><td>" + fmt(m.eoq, 1) + "</td><td>" + fmt(m.rop, 1) + "</td><td>" + fmt(m.orders_per_year, 2) +
      "</td><td>" + fmt(m.quantity_on_hand, 0) + "</td><td>" + badge(m.status === "OK", "OK", "Reorder now") + "</td></tr>";
  }).join("");
}

document.getElementById("calcBtn").addEventListener("click", async function () {
  clearMessages();
  hide(document.getElementById("invResults"));
  const res = await api("/api/inventory/calculate", "POST", readInventoryInputs());
  if (!res.ok) { show(document.getElementById("invError"), res.error); return; }
  const r = res.data;
  document.getElementById("rEoq").textContent = fmt(r.eoq, 2);
  document.getElementById("rRop").textContent = fmt(r.rop, 2);
  document.getElementById("rOrders").textContent = fmt(r.orders_per_year, 3);
  document.getElementById("rCost").textContent = fmt(r.annual_total_cost, 2);
  document.getElementById("rNote").textContent =
    "Order about every " + fmt(r.cycle_days, 1) + " days. Daily demand used: " + fmt(r.daily_demand, 3) +
    " (" + r.daily_demand_source + "). Ordering cost " + fmt(r.annual_ordering_cost, 2) +
    " + holding cost " + fmt(r.annual_holding_cost, 2) + " per year.";
  show(document.getElementById("invResults"));
});

document.getElementById("invForm").addEventListener("submit", async function (e) {
  e.preventDefault();
  clearMessages();
  const body = readInventoryInputs();
  body.name = body.medicine_name;
  body.quantity_on_hand = document.getElementById("qty").value;
  const res = await api("/api/medicines", "POST", body);
  if (!res.ok) { show(document.getElementById("invError"), res.error); return; }
  show(document.getElementById("invOk"), res.data.name + " added. EOQ = " + fmt(res.data.eoq, 2) + ", ROP = " + fmt(res.data.rop, 2) + ".");
  loadMedicines();
});

loadMedicines();
