// Run with node check.cjs. No package install or network required.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const {parse,analyse} = require("./compare.cjs");
const read = name => fs.readFileSync(path.join(__dirname,name),"utf8");
const embedded = read("compare.html").match(/^const DEMO = (.+);$/m);
assert.ok(embedded);
const raw = JSON.parse(embedded[1]);
const sha = crypto.createHash("sha256").update(raw).digest("hex");
const data = parse(raw);
const expected = JSON.parse(read("reference.json")).comparisons;
function check(x,y,at) {
  if (typeof y==="number") {
    assert.ok(Number.isFinite(x) && Math.abs(x-y)<1e-9,at+" "+x+" vs "+y);
  } else if (y && typeof y==="object") {
    assert.deepEqual(Object.keys(x).sort(),Object.keys(y).sort());
    for (const k of Object.keys(y)) check(x[k],y[k],at+"/"+k);
  } else assert.equal(x,y,at);
}
for (const ref of expected) {
  const score = analyse(data,ref.baseline.name,ref.candidate.name,ref.panels[1]);
  check(score(ref.fraction,ref.unit,sha),ref,"demo");
}
const co = JSON.parse(read("compare.html").match(/^const OPACITY = (.+);$/m)[1]);
const coRef = JSON.parse(read("../opacity_pairs/summary.json")).matched_vs_pooled;
check(analyse(parse(co),"pooled","matched","perturbed")(.5,"C/O",
    crypto.createHash("sha256").update(co).digest("hex")),coRef,"opacity");
const rawSmall=read("template.csv"),small=parse(rawSmall);
const rev=analyse(small,"B","A","clean")(.75);
assert.equal(rev.candidate.mixed.mae,.5);
assert.equal(rev.crossings.mae.fraction,2/3);
assert.equal(analyse(data,"single","widen","blend")(.25).crossings.mae.kind,"tie");
assert.equal(analyse(parse(rawSmall.replace(/,1\n/g,",0\n")),"A","B","noisy")(.1)
  .baseline.mixed.conditional_coverage,null);
assert.deepEqual(parse(rawSmall.replaceAll(",low,",',"lo,w",')).panels,small.panels);
assert.deepEqual(parse(rawSmall.replaceAll("high",'"ha""hi"')).arms,small.arms);
assert.deepEqual(parse(rawSmall.replaceAll("A,","__proto__,")).arms,["__proto__","B"]);
for(const bad of ["", rawSmall.trim().split("\n").slice(0,-1).join("\n"),rawSmall+rawSmall.split("\n")[1],
  ...[",,0,2,1",",NaN,0,2,1",",1e800,0,2,1",",1,4,3,1",",1,0,2,no",",1,0,2,1,"]
    .map(s=>rawSmall.replace(",1,0,2,1",s)),rawSmall.replace("low,1,1","low,1,2"),
    rawSmall.replace(",low,",",wrong,"),rawSmall.replace("low",'"low')]) assert.throws(()=>parse(bad));
assert.throws(()=>analyse(small,"A","A","clean"));
assert.throws(()=>analyse(small,"A","B","clean")(NaN));
console.log("Passed "+(expected.length+1)+" cross-language reports and input checks.");
