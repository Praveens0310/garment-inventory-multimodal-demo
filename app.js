/* Garment inventory tracker — client-side logic.
 * ALL garments, reviewers and sessions are FICTIONAL SAMPLES created for
 * this demo. No real garments, reviewers, participants or employers.
 * Works offline from the single page; no network calls.
 */

const GARMENTS = [
  { id: "G-001", type: "Kurta",    size: "M",    colour: "Teal",     condition: "Good",      status: "In Review",     reviewer: "Aisha Verma",  session: "2026-12-11" },
  { id: "G-002", type: "Saree",    size: "Free", colour: "Burgundy", condition: "Excellent", status: "Ready",        reviewer: "Kavya Nair",   session: "2026-12-12" },
  { id: "G-003", type: "Shirt",    size: "L",    colour: "White",    condition: "Fair",      status: "Needs Repair", reviewer: "Rohan Mehta",  session: "2026-12-11" },
  { id: "G-004", type: "Jacket",   size: "XL",   colour: "Navy",     condition: "Good",      status: "In Review",     reviewer: "Arjun Desai",  session: "2026-12-12" },
  { id: "G-005", type: "Skirt",    size: "S",    colour: "Coral",    condition: "Excellent", status: "Ready",        reviewer: "Aisha Verma",  session: "2026-12-13" },
  { id: "G-006", type: "Trousers", size: "M",    colour: "Charcoal", condition: "Good",      status: "In Review",     reviewer: "Rohan Mehta",  session: "2026-12-13" },
  { id: "G-007", type: "Dress",    size: "S",    colour: "Teal",     condition: "Fair",      status: "Needs Repair", reviewer: "Kavya Nair",   session: "2026-12-14" },
  { id: "G-008", type: "Scarf",    size: "Free", colour: "Mustard",  condition: "Excellent", status: "Ready",        reviewer: "Arjun Desai",  session: "2026-12-14" },
  { id: "G-009", type: "Kurta",    size: "L",    colour: "Burgundy", condition: "Good",      status: "In Review",     reviewer: "Aisha Verma",  session: "2026-12-15" },
  { id: "G-010", type: "Shirt",    size: "M",    colour: "Navy",     condition: "Good",      status: "Ready",        reviewer: "Rohan Mehta",  session: "2026-12-15" },
  { id: "G-011", type: "Jacket",   size: "S",    colour: "Coral",    condition: "Fair",      status: "In Review",     reviewer: "Kavya Nair",   session: "2026-12-16" },
  { id: "G-012", type: "Skirt",    size: "M",    colour: "Teal",     condition: "Excellent", status: "Ready",        reviewer: "Arjun Desai",  session: "2026-12-16" },
];

const REVIEWERS = ["Aisha Verma", "Rohan Mehta", "Kavya Nair", "Arjun Desai"];

/* Pure filter: returns the garments matching all active filters.
 * criteria: { type, status, reviewer, query } — empty string means "any".
 * query matches id / type / colour / reviewer (case-insensitive substring).
 */
function filterGarments(garments, criteria) {
  const q = (criteria.query || "").trim().toLowerCase();
  return garments.filter((g) => {
    if (criteria.type && g.type !== criteria.type) return false;
    if (criteria.status && g.status !== criteria.status) return false;
    if (criteria.reviewer && g.reviewer !== criteria.reviewer) return false;
    if (q) {
      const hay = [g.id, g.type, g.colour, g.reviewer, g.size, g.condition]
        .join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

/* Group garments by reviewer (assignment view). */
function groupByReviewer(garments) {
  const groups = {};
  for (const g of garments) {
    (groups[g.reviewer] = groups[g.reviewer] || []).push(g);
  }
  return groups;
}

/* Group garments by session date (schedule view), dates ascending. */
function groupBySession(garments) {
  const groups = {};
  for (const g of garments) {
    (groups[g.session] = groups[g.session] || []).push(g);
  }
  return Object.keys(groups).sort().map((date) => ({ date, items: groups[date] }));
}

/* ---- DOM rendering (browser only) ---- */

function renderTable(rows) {
  const tbody = document.getElementById("inventory-body");
  if (!rows.length) {
    tbody.innerHTML = '<tr><td colspan="8">No garments match the current filters.</td></tr>';
    return;
  }
  tbody.innerHTML = rows.map((g) => (
    `<tr><td>${g.id}</td><td>${g.type}</td><td>${g.size}</td><td>${g.colour}</td>` +
    `<td>${g.condition}</td><td>${g.status}</td><td>${g.reviewer}</td><td>${g.session}</td></tr>`
  )).join("");
}

function renderAssignments(rows) {
  const groups = groupByReviewer(rows);
  const el = document.getElementById("assignment-view");
  el.innerHTML = Object.keys(groups).sort().map((name) => (
    `<h3>${name} — ${groups[name].length} garment(s)</h3><ul>` +
    groups[name].map((g) => `<li>${g.id} · ${g.type} (${g.colour}, ${g.size}) — ${g.status}, session ${g.session}</li>`).join("") +
    `</ul>`
  )).join("") || "<p>No garments match the current filters.</p>";
}

function renderSchedule(rows) {
  const sessions = groupBySession(rows);
  const el = document.getElementById("schedule-view");
  el.innerHTML = sessions.map((s) => (
    `<h3>${s.date} — ${s.items.length} garment(s)</h3><ul>` +
    s.items.map((g) => `<li>${g.id} · ${g.type} (${g.colour}) — ${g.reviewer}, ${g.status}</li>`).join("") +
    `</ul>`
  )).join("") || "<p>No garments match the current filters.</p>";
}

function readCriteria() {
  return {
    type: document.getElementById("filter-type").value,
    status: document.getElementById("filter-status").value,
    reviewer: document.getElementById("filter-reviewer").value,
    query: document.getElementById("search").value,
  };
}

function refresh() {
  const rows = filterGarments(GARMENTS, readCriteria());
  document.getElementById("result-count").textContent =
    `${rows.length} of ${GARMENTS.length} garments shown`;
  renderTable(rows);
  renderAssignments(rows);
  renderSchedule(rows);
}

function initInventory() {
  ["filter-type", "filter-status", "filter-reviewer", "search"].forEach((id) => {
    document.getElementById(id).addEventListener("input", refresh);
  });
  refresh();
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { GARMENTS, REVIEWERS, filterGarments, groupByReviewer, groupBySession };
}
