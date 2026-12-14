// node RayAudit.cjs ../tmp/full 256
// Verify the supplied certificate indices using the independently developed
// diagonal-lane representation. Check the coverage and subdivision, not
// the contents of the individual finite trajectories.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const S = require('./strips.cjs');
const dir = process.argv[2] || '../tmp/full', H = Number(process.argv[3] || 256);
const mod4 = h => (h%4+4)%4;
const lane = (h,r)=> 4*r + mod4(h);
const lanes=new Map();
for(let z=0;z<16;z++){
  const x=z%4, y=z>>2;
  for (const [h,r] of S.blank.slice(9977)){
    const key=lane(h+x+y,r-x+y);
    lanes.set(key,(lanes.get(key)??0)|(1<<z));
  }
}
assert.equal(lanes.size,34);
const keys=[...lanes.keys()];
const marks=new Uint16Array(65536*34);
const count=new Uint16Array(65536),extra=new Uint16Array(65536);
const height=new Int8Array(65536);
const expected=new Uint8Array(65536),statsSeen=new Uint8Array(65536);
for(let mask=1;mask<65536;mask++){
  if(!(mask&0xf)||!(mask&0x1111))continue;
  expected[mask]=1;
  for(let z=0;z<16;z++)if(mask&(1<<z))height[mask]=Math.max(height[mask],(z%4)+(z>>2));
}
function lines(file){
  const data=fs.readFileSync(path.join(dir,file),'utf8').trimEnd().split(/\r?\n/);
  data.shift();return data;
}
let rows=0,additional=0,base=0,masks=0,wide=0;
const values=new Map();
for(const file of fs.readdirSync(dir).filter(f=>/^rays-\d+\.csv$/.test(f))){
  for(const row of lines(file)){
    const [m,x,y,E,t,D,dx,dy,c,delay,inc,passes,all,k]=row.split(',').map(Number);
    assert(expected[m]===1);
    const h=-x-y,r=x-y,q=lane(h,r),j=keys.indexOf(q);
    assert(j>=0&&!!(lanes.get(q)&m));
    const b=(h-height[m]-H),lev=Math.floor(b/4);
    assert(lev>=0);
    const wideOrbit=m===0x4238&&r===-29&&x%2===0;
    assert.equal(k,wideOrbit?10:1);
    const idx=m*34+j,bit=1<<(lev%k);
    assert(!(marks[idx]&bit),'duplicate normalized residue');
    marks[idx]|=bit;
    assert(E>0 && t>=E && t-E<104 && D>=0);
    assert(Math.abs(dx)===2&&Math.abs(dy)===2);
    assert(c>0&&c+4*k<=h-height[m]&&delay<=all&&passes>0&&inc>=0);
    const skipped=Math.floor(lev/k);
    count[m]++;extra[m]+=skipped;additional+=skipped;rows++;
    const name=[k,delay,inc,passes].join('/');
    values.set(name,(values.get(name)??0)+1);
  }
}
for(let m=1;m<65536;m++)if(expected[m]){
  for(let j=0;j<34;j++){
    const q=keys[j];
    const r=Math.floor(q/4),h=mod4(q);
    const wideOrbit=m===0x4238&&r===-29&&mod4(r-h)===0;
    const exists=(lanes.get(q)&m)!==0;
    const want=exists?(wideOrbit?1023:1):0;
    assert.equal(marks[34*m+j],want,'missing or unexpected residue');
    base+=+exists;wide+=+(exists&&wideOrbit);
  }
}
for(const file of fs.readdirSync(dir).filter(f=>/^stats-\d+\.csv$/.test(f))){
  for(const row of lines(file)){
    const [m,near,skip,rays,steps,missing]=row.split(',').map(Number);
    assert(expected[m]===1 && statsSeen[m]===0);
    statsSeen[m]=1;masks++;
    assert(near===skip&&skip===extra[m]&&rays===count[m]&&steps>0&&missing===0);
  }
}
assert.deepEqual(statsSeen,expected);
assert.deepEqual([masks,base,wide,rows],[57856,1832960,1,1832969]);
console.log({masks,base,wide,rows,additional});
console.log([...values].filter(([name])=>name.split('/')[2]!== '0'));
