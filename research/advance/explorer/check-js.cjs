/* Decode the scripts in the distributed HTML. No DOM or browser is involved. */
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const crypto = require("node:crypto");
const assert = require("node:assert/strict");
const doc = fs.readFileSync(path.join(__dirname,"langton-lab.html"),"utf8");
const read = id => {
  const split=doc.split('id="'+id+'">');
  assert.equal(split.length,2);
  return split[1].split("</script>")[0];
};
const material=read("lab-data");
const hash=s=>crypto.createHash("sha256").update(s).digest("hex");
const stringify=obj=>JSON.stringify(obj,(_,v)=>typeof v==="bigint"?v.toString():v);
const construct=vm.runInNewContext(read("lab-logic")+"\ncreateLangtonLab");
const L=construct(JSON.parse(material));
const test=JSON.parse(fs.readFileSync(0,"utf8"));

for (const bad of [""," ","1.0","-1","+3","1e5","0x80","1,11","1,,555","10²⁴","①","1 2","4,200,0"]) {
  assert.throws(()=>L.parseInteger(bad),e=>e.name==="RangeError");
}
assert.equal(L.parseInteger(" ００４２ "),42n);
assert.equal(L.parseInteger("２００，０１３"),200013n);
assert.equal(L.parseInteger("9,007,199,254,740,993"),9007199254740993n);
assert.throws(()=>L.parseInteger("0",1n));
assert.throws(()=>L.query(-1n,1n));
assert.throws(()=>L.query(0n,0n));
assert.throws(()=>L.threshold(5n));
assert.throws(()=>L.onset(-1n));
assert.throws(()=>L.trace(10n));
assert.throws(()=>L.trace(513n));

const points=crypto.createHash("sha256");
const packed={
  data:hash(material),
  thresholds:test.lengths.map(s=>[L.threshold(BigInt(s),false),L.threshold(BigInt(s),true)]),
  queries:test.cases.map(([budget,length])=>{
    const b=BigInt(budget),r=BigInt(length);
    const q=L.query(b,r),a=r>=5n && b>=225n ? L.xValue(b,r) : null;
    const residual=r>=6n ? L.residual(b,r) : null;
    const rows=[q];
    if (q.example_tie) rows.push(q.example_tie);
    if (q.also_X) rows.push(q.also_X);
    if (q.all_Y_indices_from_minimum) {
      assert.throws(()=>L.yMember(q,q.minimum_Y_index-1n));
      rows.push(L.yMember(q,q.minimum_Y_index+10n**30n));
    }
    for (const z of rows) points.update(stringify(L.points(z))+"\n");
    return [q,a,residual];
  }),
  points:points.digest("hex"),
  masses:test.masses.map(s=>{
    const m=BigInt(s),state=L.onset(m);
    let digest=null;
    if (state && m<=512n) {
      const z=L.trace(m);
      digest=hash(stringify([z.seed,z.bits,z.visits]));
    }
    return [state,digest];
  }),
  phases:Object.fromEntries(L.phases)
};
process.stdout.write(stringify(packed));
