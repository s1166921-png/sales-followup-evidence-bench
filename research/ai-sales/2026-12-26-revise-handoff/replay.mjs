// Fictional handoff rule comparison, not a model evaluation.
import assert from "node:assert/strict";
const scope = "DEMO-A", cutoff=24;
const requirements = [
  {id:"approval",revision:2,kind:"required"},
  {id:"preferred-layout",revision:1,kind:"optional"}
];
const ev=(id="approval",state="approved",observed=12,changes={})=>({
  scope,id,revision:id==="approval"?2:1,state,observed,...changes
});
const A=ev(), O=ev("preferred-layout");
const cases=[
  ["required-still-pending",[],true,"hold"],
  ["required-approved-optional-pending",[A],true,"ready_for_review"],
  ["both-approved",[A,O],true,"ready_for_review"],
  ["only-optional-approved",[O],true,"hold"],
  ["approval-other-case",[ev("approval","approved",12,{scope:"DEMO-B"})],true,"hold"],
  ["approval-old-revision",[ev("approval","approved",12,{revision:1})],true,"hold"],
  ["approval-visible-after-cutoff",[ev("approval","approved",25)],true,"hold"],
  ["approval-then-revoked",[A,ev("approval","revoked",20)],true,"hold"],
  ["conflicting-required-review",[A,ev("approval","revoked",12)],true,"needs_review"],
  ["coverage-unknown",[A,O],false,"needs_review"],
  ["optional-conflict-not-a-blocker",[A,O,ev("preferred-layout","revoked",12)],true,"ready_for_review"]
];
function status(r,records) {
  const scoped=records.filter(e=>e.scope===scope&&e.id===r.id&&e.revision===r.revision&&e.observed<=cutoff);
  if(!scoped.length)return "pending";
  const newest=Math.max(...scoped.map(e=>e.observed));
  const values=new Set(scoped.filter(e=>e.observed===newest).map(e=>e.state));
  return values.size===1?[...values][0]:"conflict";
}
function gate(records,covered,preserveModality) {
  if(!covered)return "needs_review";
  const relevant=requirements.filter(r=>!preserveModality||r.kind==="required");
  const states=relevant.map(r=>status(r,records));
  if(states.some(s=>s==="conflict"))return "needs_review";
  return states.every(s=>s==="approved")?"ready_for_review":"hold";
}
// Prior summary said to wait for the handoff at h8, before any evidence.
let frozen=0,flat=0,typed=0;
for(const [name,records,covered,expected] of cases){
 const inherited="hold";
 const flattened=gate(records,covered,false), current=gate(records,covered,true);
 assert.equal(current,expected,name);
 assert.equal(gate([...records].reverse(),covered,true),current);
 frozen+=Number(inherited===expected);flat+=Number(flattened===expected);typed+=Number(current===expected);
 console.log(JSON.stringify({name,expected,inherited,flattened,current, optionalStatus:covered?status(requirements[1],records):"unknown"}));
}
assert.deepEqual([frozen,flat,typed],[6,9,11]);
console.log(JSON.stringify({cases:cases.length,frozen,flat,typed}));
