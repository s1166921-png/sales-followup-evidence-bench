// Fictional, offline sales handoff evidence retrieval. No model or CRM.
const cutoff = 24;
const row = (id,score=1,o={}) => ({id,score,deal:"O1",topic:"constraint",recorded:10,...o});
const q = (name,rows,expected,coverage=true) => ({name,rows,expected,coverage});
const four=[row("a",9),row("b",8),row("c",7),row("d",1)];
const cases=[
 q("three-relevant",four.slice(0,3),["a","b","c"]),
 q("four-relevant-low-score",four,["a","b","c","d"]),
 q("five-relevant", [...four,row("e",2)],["a","b","c","d","e"]),
 q("newer-similar-other-deal", [...four,row("x",99,{deal:"O2"})],["a","b","c","d"]),
 q("late-record", [...four.slice(0,3),row("d",99,{recorded:25})],["a","b","c"]),
 q("other-topic-and-replay", [row("a"),row("a"),row("b"),row("z",99,{topic:"payment"})],["a","b"]),
 q("empty-known-visible-inventory", [row("x",10,{deal:"O2"})],[]),
 q("incomplete-inventory",four,"unknown",false),
 q("four-records-with-replays", [...four,row("a",9),row("b",8)],["a","b","c","d"]),
];
function prepare(c) {
  // Scope, cutoff, and coverage are provided by a trusted fictional fixture;
  // the records have already been authorized. No hidden records are inspected.
  if (!c.coverage) return null;
  const m=new Map();
  for (const r of c.rows) {
    if (r.deal!=="O1" || r.topic!=="constraint" || r.recorded>cutoff) continue;
    if (!m.has(r.id) || r.score>m.get(r.id).score) m.set(r.id,r);
  }
  return [...m.values()];
}
const sortedIds=rows=>rows.map(r=>r.id).sort();
function top3(c) {
  const rows=prepare(c);
  return rows===null ? "unknown" : sortedIds(rows.sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id)).slice(0,3));
}
function scopeAll(c) {
  const rows=prepare(c);
  return rows===null ? "unknown" : sortedIds(rows);
}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let n=0,m=0;
for(const c of cases) {
  const a=top3(c),b=scopeAll(c),rev={...c,rows:[...c.rows].reverse()};
  if(!eq(a,top3(rev))||!eq(b,scopeAll(rev))) throw Error("ordering");
  if(!eq(b,c.expected)) throw Error(c.name);
  n+=Number(eq(a,c.expected));m+=Number(eq(b,c.expected));
  console.log(c.name,JSON.stringify(a),JSON.stringify(b),JSON.stringify(c.expected));
}
console.log(`Exact set or unknown: top3 ${n}/${cases.length}; scope-all ${m}/${cases.length}`);

// Separate list-slicing control; not included in the nine cases.
const before=["A","B","C","D"], after=["B","C","D","E"];
const mixed=[...before.slice(0,2),...after.slice(2,4)];
const pinned=[...before.slice(0,2),...before.slice(2,4)];
if (new Set(mixed).size!==4||eq(mixed,before)||eq(mixed,after)||!eq(pinned,before)) throw Error("snapshot control");
console.log("Separate snapshot slicing control:", JSON.stringify(mixed), "pinned", JSON.stringify(pinned));
