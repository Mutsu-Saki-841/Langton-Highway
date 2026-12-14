'use strict';
// Integer Langton's ant engine. White = 0 (right), black = 1 (left).
// The finite scratch board is NOT a torus: every exit aborts the calculation.
const assert = require('node:assert/strict');
const P = 104;
const W = '10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110';
assert.equal(W.length, P);
assert.equal((W + W).indexOf(W, 1), P);
const period = Uint8Array.from(W, Number);
const suffix = parseInt(W.slice(-32), 2) | 0;
const legal = new Uint8Array(1024);
for (let i = 0; i < P; i++) legal[parseInt((W+W).slice(i,i+10), 2)] = 1;
const R=1024, B=2*R, origin=R*B+R, limit=500000;
const pos=(x,y)=>origin+x+B*y, X=p=>(p&(B-1))-R, Y=p=>(p>>11)-R;
const h=p=>-X(p)-Y(p);
const steps = [B, 1, -B, -1];
const cells=new Uint8Array(B*B), parity=new Uint8Array(B*B);
const touched=new Int32Array(limit+1024), path=new Int32Array(limit+1);
const bits=new Uint8Array(limit);
let size=0;
function valid(p) {
  return Math.abs(X(p)) < R-8 && Math.abs(Y(p)) < R-8;
}
// After one period, check exact agreement with the translated starting
// board on the entire future read set. For step d=(2a,2b), a,b=+-1,
// a*x-b*y and x mod 2 classify d-lines. Their progress coordinate is a*x.
const first = new Int32Array(8*B);
function key(p,a,b) {return 2*(a*X(p)-b*Y(p)+2*B)+(p&1)}
function permanent(t) {
  const p=path[t-P], q=path[t], d=q-p;
  const a=(X(q)-X(p))/2, b=(Y(q)-Y(p))/2;
  assert(Math.abs(a)===1 && Math.abs(b)===1);
  for(let i=t-P;i<t;i++) first[key(path[i],a,b)]=1000000;
  for(let i=t-P;i<t;i++) {
    const z=path[i], k=key(z,a,b);
    first[k]=Math.min(first[k], a*X(z));
    parity[z]^=1;
  }
  let ok=true;
  for(let i=0;i<size&&ok;i++) {
    const z=touched[i], k=key(z,a,b), min=first[k];
    if(a*X(z)<min)continue;
    // Check both inclusions. The mark bit in cells is not a colour.
    if(((cells[z]^parity[z])&1) && !(cells[z+d]&1)) ok=false;
    if(a*X(z)>min && (cells[z]&1) && !((cells[z-d]^parity[z-d])&1)) ok=false;
  }
  for(let i=t-P;i<t;i++) { parity[path[i]]=0; first[key(path[i],a,b)]=1000000; }
  return ok;
}
first.fill(1000000);
function run(seed) {
  for(let i=0;i<size;i++) cells[touched[i]]=0;
  size=0;
  for(const z of seed) {
    assert(valid(z)&&!cells[z]);
    cells[z]=3; touched[size++]=z;
  }
  let p=origin, dir=0, reg=0, defects=0, contact=-1;
  path[0]=p;
  next: for(let i=0;i<limit;i++) {
    if(!valid(p))throw Error('scratch board exhausted');
    const old=cells[p], bit=old&1;
    if(!old)touched[size++]=p;
    else if(contact<0 && bit && seed.includes(p))contact=i;
    bits[i]=bit;
    cells[p]=2|(1-bit);
    dir=(dir+1-2*bit)&3;
    path[i+1]=p+=steps[dir];
    reg=reg<<1|bit;
    if(i>=9 && !legal[reg&1023])defects++;
    if(reg!==suffix || i<P-1)continue;
    const s=i+1-P;
    for(let j=0;j<P;j++)if(bits[s+j]!==period[j])continue next;
    if(!permanent(i+1))continue;
    let onset=s;
    while(onset>0 && bits[onset-1]===bits[onset-1+P])onset--;
    return {s, onset, defects, contact, dx:X(p)-X(path[s]), dy:Y(p)-Y(path[s])};
  }
  throw Error('no certified tail within limit');
}
// Complete prefix [0,E-1), then the step E-1 mismatches its trailing phase.
// All reads starting at E-1 have to be on the same outer side of both cuts.
// Carry the nine most recent bits so the ten-bit defect count also pumps.
function cuts(result, H, observer=9) {
  const {s,onset,dx,dy}=result;
  let lo=Infinity,hi=-Infinity;
  for(let t=onset-1;t<s+P;t++) {
    const z=h(path[t]); lo=Math.min(lo,z);hi=Math.max(hi,z);
  }
  if(dx+dy<0)hi=Infinity;
  if(dx+dy>0)lo=-Infinity;
  const words=Array.from({length:H+1},()=>[]);
  const visits=new Int32Array(H+1), bad=new Int32Array(H+1);
  let reg=0;
  for(let i=0;i<onset-1;i++){
    const src=path[i],dst=path[i+1],u=h(src),v=h(dst),c=Math.max(u,v);
    reg=((reg<<1)|bits[i])&1023;
    if(u>=0&&u<H){visits[u]++; if(i>=9&&!legal[reg])bad[u]++}
    if(c>=1&&c<=H){
      const move=dst-src;
      words[c].push(X(dst)-Y(dst),move,reg&((1<<observer)-1),Math.min(i+1,observer));
    }
  }
  const pairs=[];
  next:for(let c=1;c+4<=H;c++){
    if(!(hi<c || lo>=c+4))continue;
    const a=words[c],b=words[c+4];
    if(a.length!==b.length||!a.length)continue;
    for(let j=0;j<a.length;j++)if(a[j]!==b[j])continue next;
    let delay=0,def=0;
    for(let z=c;z<c+4;z++){delay+=visits[z];def+=bad[z]}
    pairs.push({c,delay,def,cross:a.length/4});
  }
  return pairs;
}
const tri=[[[0,0],[1,0],[2,0]],[[0,0],[0,1],[0,2]],[[0,0],[1,0],[0,1]],[[0,0],[1,0],[1,1]],[[0,0],[0,1],[1,1]],[[1,0],[0,1],[1,1]]];
// Normalize to min h = 0 at the anchor. An anchor need not be occupied.
function offsets(shape) {
  const maxSum=Math.max(...shape.map(([x,y])=>x+y));
  return shape.map(([x,y])=>x+B*(y-maxSum));
}
function blankTrace(H, span){
  const ref=run([]);
  assert(ref.s===9977 && ref.dx===-2 && ref.dy===-2);
  const V=-2-2*B;
  const block=Array.from(path.slice(ref.s,ref.s+P));
  const low=Math.min(...block.map(h)),high=Math.max(...block.map(h));
  const transient=Array.from(path.slice(0,ref.s));
  assert(H>Math.max(...transient.map(h),high));
  const list=transient.slice();
  for(let k=0;low+4*k<H+4+span;k++)
    for(let z of block)list.push(z+k*V);
  return {ref,list,low,high};
}
function cases(shape,H,list) {
  const off=offsets(shape), anchors=new Map();
  for(let i=0;i<list.length;i++)for(const z of off) {
    const a=list[i]-z;
    assert(valid(a));
    if(h(a)<H+4&&!anchors.has(a))anchors.set(a,i);
  }
  return Array.from(anchors,([z,t])=>({seed:off.map(q=>q+z),t,far:h(z)>=H}));
}
module.exports={run,cuts,path,bits,h,tri,offsets,blankTrace,cases,valid,X,Y,pos,W,P,legal,B};

