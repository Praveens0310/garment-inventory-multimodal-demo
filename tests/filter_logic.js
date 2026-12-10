/* Node harness for the inventory filter/grouping logic in ../app.js.
 * Run:  node tests/filter_logic.js
 * Exits non-zero on any failed assertion.
 */
const assert = require("assert");
const { GARMENTS, filterGarments, groupByReviewer, groupBySession } = require("../app.js");

const all = (c) => filterGarments(GARMENTS, c);

assert.strictEqual(GARMENTS.length, 12, "12 synthetic garments");

// No criteria -> everything.
assert.strictEqual(all({}).length, 12);
// Type filter.
assert.strictEqual(all({ type: "Kurta" }).length, 2);
assert.strictEqual(all({ type: "Scarf" }).length, 1);
// Status filter.
assert.strictEqual(all({ status: "Ready" }).length, 5);
assert.strictEqual(all({ status: "Needs Repair" }).length, 2);
// Reviewer filter.
assert.strictEqual(all({ reviewer: "Aisha Verma" }).length, 3);
// Combined filters.
assert.strictEqual(all({ type: "Kurta", status: "In Review" }).length, 2);
assert.strictEqual(all({ reviewer: "Kavya Nair", status: "Ready" }).length, 1);
// Text search (case-insensitive, matches id/type/colour/reviewer).
assert.strictEqual(all({ query: "teal" }).length, 3);
assert.strictEqual(all({ query: "TEAL" }).length, 3);
assert.strictEqual(all({ query: "G-007" }).length, 1);
assert.strictEqual(all({ query: "aisha" }).length, 3);
assert.strictEqual(all({ query: "zzz-no-match" }).length, 0);
// Search + filter combined.
assert.strictEqual(all({ query: "teal", status: "Ready" }).length, 1);

// Assignment view: 4 reviewers, 3 garments each.
const byReviewer = groupByReviewer(GARMENTS);
assert.deepStrictEqual(Object.keys(byReviewer).sort(),
  ["Aisha Verma", "Arjun Desai", "Kavya Nair", "Rohan Mehta"]);
for (const name of Object.keys(byReviewer)) {
  assert.strictEqual(byReviewer[name].length, 3, name);
}

// Schedule view: 6 dates, 2 garments each, ascending.
const sessions = groupBySession(GARMENTS);
assert.strictEqual(sessions.length, 6);
assert.strictEqual(sessions[0].date, "2026-12-11");
assert.strictEqual(sessions[5].date, "2026-12-16");
for (const s of sessions) assert.strictEqual(s.items.length, 2, s.date);

console.log("filter_logic.js: all assertions passed (" + GARMENTS.length + " garments, 6 sessions, 4 reviewers)");
