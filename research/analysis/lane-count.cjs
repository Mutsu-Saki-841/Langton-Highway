// Independent count by inclusion-exclusion. No mask enumeration.
'use strict';
const {blank}=require('./strips.cjs');
const assert=require('node:assert/strict');
for(const n of [3,4]) {
  const all=(1<<(n*n))-1, y=(1<<n)-1, x=all/y;
  const lanes=new Map();
  for(let i=0;i<n;i++) for(let j=0;j<n;j++) for(const [h,r] of blank.slice(9977)){
    // Anchor = read position minus (i,j).
    const lane=(r-i+j)*4+((h+i+j)%4+4)%4;
    lanes.set(lane,(lanes.get(lane)||0)|(1<<(i+n*j)));
  }
  // f(S) counts masks disjoint from S. Normalization requires at least
  // one bit in row 0 and at least one in column 0.
  const f=mask=>2**(n*n-mask.toString(2).replaceAll('0','').length);
  const norm=f(0)-f(x)-f(y)+f(x|y);
  let rays=0,raw=0;
  for(const v of lanes.values()) {
    rays+=norm-f(v)+f(v|x)+f(v|y)-f(v|x|y);
    raw+=f(0)-f(v);
  }
  assert.deepEqual([norm,lanes.size,rays,raw],
    n===3?[400,30,11168,14026]:[57856,34,1832960,2059982]);
  console.log({n,norm,lanes:lanes.size,rays,raw});
}
