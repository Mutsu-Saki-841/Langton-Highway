// Two independent perturbation distances and an exact onset certificate.
// The four finite crossing records prove the two-parameter family. Values
// checked in the final loop are implementation tests, not the induction.
'use strict';
const assert=require('node:assert/strict');
const {snapshot,hr,xy,standard}=require('./strips.cjs');
function instance(n,m) {
  return [[-136-2*n,-112-2*n],[-136-2*n,-111-2*n],[-139-2*m,161+2*m]].map(hr);
}
const seed=instance(0,0);
assert.deepEqual(seed,[[248,-24],[247,-25],[-22,-300]]);
const p=snapshot(seed);
const T=p.onset, P=104;
assert.equal(T,149412);
assert.equal(p.begin,T);
assert.deepEqual(xy([p.h[T],p.r[T]]),[-22,-46]);
assert.equal(p.a[T],2);
assert.deepEqual(p.b.slice(T),standard);
assert.equal(p.b[T-1],1);
assert.equal(p.b[T+P-1],0);
assert.equal(p.h[T+P]-p.h[T],0);
assert.equal(p.r[T+P]-p.r[T],4);
const h=p.h, g=p.r.map(v=>-v);
// From the last mismatch onwards h<=71 and g<=-23. The tail translates
// by (0,-4) in (h,g), so neither cut pair is reached again.
assert.equal(Math.max(...h.slice(T-1)),71);
assert.equal(Math.max(...g.slice(T-1)),-23);
function cutter(x,y) {
  function record(c) {
    const word=[];
    for (let t=1;t<=T;t++) if ((x[t-1]<c)!==(x[t]<c))
      word.push([y[t],p.a[t]]);
    return word;
  }
  const left=record(100),right=record(104);
  assert.deepEqual(left,right);
  let count=0, transverse=-Infinity, first=Infinity, last=-1;
  for(let t=0;t<T;t++) if (x[t]>=100) {
    if (x[t]<104) count++;
    transverse=Math.max(transverse,y[t]);
    first=Math.min(first,t);
    last=t;
  }
  return {length:left.length,count,transverse,first,last};
}
const H=cutter(h,g), G=cutter(g,h);
assert.deepEqual(H,{length:40,count:208,transverse:50,first:12310,last:32586});
assert.deepEqual(G,{length:54,count:208,transverse:53,first:40762,last:102014});
assert(H.last<G.first);
// Replicating the h-strip leaves the g-strip entirely inside the retained
// h<100 region and leaves its local history intact. Hence the independent
// g-strip pump stays valid, with the same preperiod cost of 208 steps.
console.log({H,G,T});
for(const [n,m] of [[0,1],[1,0],[1,1],[0,100],[100,0],[5,7],[20,30],[125,99]]) {
  const q=snapshot(instance(n,m)),e=q.onset;
  assert.equal(e,T+208*(n+m));
  assert.deepEqual([q.h[e],q.r[e],q.a[e]],[68,24,2]);
}
console.log('Eight direct numerical checks passed.');
