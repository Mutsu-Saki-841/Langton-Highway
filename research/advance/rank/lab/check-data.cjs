/* Verify the actual scripts inside the standalone page, without a browser. */
"use strict";
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const crypto=require("node:crypto"),assert=require("node:assert/strict");
const page=fs.readFileSync(path.join(__dirname,"langton-thresholds.html"),"utf8");
const body=id=>page.split('id="'+id+'">')[1].split("</script>")[0];
const data=JSON.parse(body("rank-data"));
const create=vm.runInNewContext(body("rank-engine")+"\n;buildThresholdModel",{});
const L=create(data);
const cases=JSON.parse(fs.readFileSync(0,"utf8"));
const rows=[], lives=[], seedSeen=new Set(), inspected=new Set(), links=new Set();
let steps=0, delays=0, minima=0, maximum=0, symbolic=0;
const sites=s=>s.map(([x,y])=>x+","+y).sort().join(" ");
const selected=new Set([4,5,6,7,8,9,10,13,14,39,104,105,133,4096]);
function play(rec,checkFrames,scope) {
  const sim=L.play(rec);
  if (!sim) { assert.ok(rec.e>40000n);symbolic++;return; }
  if(scope==="base") minima++;else if(scope==="latest") maximum++;else if(scope==="delay") delays++;
  steps+=sim.last+1;
  if (!checkFrames) return;
  const seed=sites(sim.initial);
  if(inspected.has(seed)) return;
  inspected.add(seed);
  const buf=Buffer.alloc(12*(sim.last+1));
  for(let i=0;i<=sim.last;i++) {
    buf.writeInt32LE(sim.X[i],12*i);
    buf.writeInt32LE(sim.Y[i],12*i+4);
    buf.writeUInt16LE(sim.mass[i],12*i+8);
    buf[12*i+10]=sim.H[i];buf[12*i+11]=Number(sim.w[i]);
  }
  const hash=crypto.createHash("sha256").update(buf).digest("hex");
  lives.push([seed,sim.e,rec.phase,hash,scope]);
}
for(const [mass,span,n,budgets] of cases) {
  const m=BigInt(mass),k=BigInt(span),Q=L.bounds(m,k);
  const low=L.witness(Q,false);
  play(low,true,"base");
  seedSeen.add(Q.low.id);
  let family=null;
  if(m) {
    const r=L.witness(Q,true,BigInt(n));
    links.add(r.pair.deal.id);
    play(r,selected.has(Number(k)) && (m<=23n || k===8n),"delay");
    family=[sites(r.old),sites(r.extra),r.cost,r.e,r.split,r.phase,r.dx,r.dy,r.g.p,r.g.a,r.g.q];
  } else assert.equal(Q.d,null);
  const outcomes=[];
  for(const budget of budgets) {
    const B=BigInt(budget),regime=L.regime(Q,B),res=L.finite(Q,B);
    const last=L.latest(Q,B);
    outcomes.push([regime,res?.count??null,res?.e??null,last?.cost??null]);
    if(last && !inspected.has(sites(last.old))) play(last,true,"latest");
  }
  rows.push([Q.b,Q.d,sites(low.old),family,outcomes]);
}
assert.equal(seedSeen.size,data.refs.length);
// A bridge can be locally sharp for a fixed t and never minimize the
// unrestricted envelope over t. Replay this alternative independently.
const canonical=links.size;
for(let k=5n;k<=14n;k++) {
  const q=L.bounds(22n,k);
  for(const pair of q.pairs) if(!links.has(pair.deal.id)) {
    const rec=L.witness({...q,winner:pair},true,0n);
    play(rec,true,"alternative");
    links.add(pair.deal.id);
  }
}
assert.equal(links.size,data.bridges.length);
// Check even the stored maximum rows that are tied or outside a requested
// threshold. The ordinary query above tests their selection independently.
let census=0;
for(const [k,entries] of Object.entries(data.census)) {
  for(const [m,c,n,t,p,sites] of entries) if(sites) {
    const rec={m:BigInt(m),k:BigInt(k),n:0n,latest:true,delay:false,
      base:{w:null,e:t,p},old:sites,extra:[],e:BigInt(t),phase:p,cost:BigInt(c)};
    play(rec,true,"census");
    census++;
  }
}
assert.equal(census,400);
process.stdout.write(JSON.stringify({rows,lives,steps,minima,maximum,delays,symbolic,census,
    baseTypes:seedSeen.size,bridgeTypes:links.size,canonical},(_,v)=>typeof v==="bigint"?String(v):v));
