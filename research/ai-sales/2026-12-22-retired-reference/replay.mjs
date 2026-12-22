// Synthetic case-lookup replay. Run: node replay.mjs
const CUT = 24, UNKNOWN = "unknown", REVIEW = "review";
const event = (t, kind, from, to, { visible = t, scope = "case-1" } = {}) =>
  ({ t, visible, scope, kind, from, to });
const a = event(1, "add", null, "A");
const b = event(4, "replace", "A", "B");
const cases = [
  ["unchanged", [a], ["A"]],
  ["replacement", [a, b], ["B"]],
  ["addition", [a, event(4, "add", null, "B")], ["A", "B"]],
  ["cross-case decoy", [a, event(4, "replace", "A", "Z", { scope: "case-2" })], ["A"]],
  ["future effective date", [a, event(25, "replace", "A", "B", { visible: 4 })], ["A"]],
  ["late recording", [a, event(4, "replace", "A", "B", { visible: 25 })], ["A"]],
  ["two replacements", [a, b, event(8, "replace", "B", "C")], ["C"]],
  ["conflicting replacement", [a, b, event(8, "replace", "A", "C")], REVIEW],
  ["retirement", [a, event(8, "retire", "A", null)], []],
  ["no alias evidence", [event(4, "add", null, "B")], UNKNOWN],
];
function getRows(all) {
  return all.filter(e => e.scope === "case-1" && e.t <= CUT && e.visible <= CUT)
    .sort((x, y) => x.t - y.t);
}
function answers(all) {
  const rows = getRows(all);
  if (!rows.some(e => e.from === "A" || e.to === "A")) return [UNKNOWN, UNKNOWN, UNKNOWN];
  const inForce = new Set();
  let lifecycle;
  for (const e of rows) {
    if (e.kind !== "add" && !inForce.delete(e.from)) { lifecycle = REVIEW; break; }
    if (e.to !== null) inForce.add(e.to);
  }
  const latest = rows.at(-1).to;
  return [["A"], latest === null ? [] : [latest], lifecycle ?? [...inForce].sort()];
}
const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
const hits = [0,0,0];
for (const [label, rows, expect] of cases) {
  const actual = answers(rows);
  if (!equal(actual, answers([...rows].reverse()))) throw Error("Order regression: " + label);
  if (!equal(actual[2], expect)) throw Error("Expected decision: " + label);
  actual.forEach((x,i) => { hits[i] += +equal(x,expect); });
  console.log(label, JSON.stringify({ expect, actual }));
}
if (!equal(hits, [5,8,10])) throw Error("Unexpected comparison: " + hits);
console.log("Correct out of " + cases.length + ": " + hits.join(" / "));
