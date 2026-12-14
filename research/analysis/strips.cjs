// Reproducible finite certificates for the *infinite* rays of translations.
// node strips.cjs [area=3] [depth=64] [csv output path]
// Only Node's standard library is used. The finite leftovers are reported,
// deliberately not counted as verified by this program.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const T = 9977, P = 104;
// Coordinates h=-x-y and r=x-y. A blank period adds (4,0).
const dh = [-1,-1,1,1], dr = [-1,1,1,-1]; // N,E,S,W
const mod = n => (n%4+4)%4;
const W = 2**24;
const xy = ([h,r]) => [(r-h)/2,(-r-h)/2];
const hr = ([x,y]) => [-x-y,x-y];
function key(h,r) { return h*W+r; }
function unkey(k) { const h = Math.round(k/W); return [h,k-h*W]; }
function flip(set,k) { const bit = set.delete(k); if (!bit) set.add(k); return +bit; }
const CAP = 750000;
// The ant and its one-block translates stay in |h|,|r| <= CAP+4.
// Seeds are range checked too. W therefore separates all lanes exactly.
const H = new Int32Array(CAP+1), R = new Int32Array(CAP+1);
const A = new Uint8Array(CAP+1), B = new Uint8Array(CAP+1);
const kmp = new Int32Array(P);
let standard;

// Endpoint t is immediately AFTER a candidate block. Write S for its read
// support, K,K' for the boards at its start/end and D for its displacement.
// If K' XOR (K+D) avoids S+D, S+2D, ... then all future reads repeat.
function permanent(t,ink) {
  const u=H[t]-H[t-P], v=R[t]-R[t-P];
  if (A[t]!==A[t-P] || !((Math.abs(u)===4 && v===0) || (u===0 && Math.abs(v)===4))) return false;
  const delta=key(u,v), diff=new Set(ink), first=new Map();
  for (const k of ink) flip(diff,k+delta);
  const sign=Math.sign(u+v);
  for (let j=t-P;j<t;j++) {
    flip(diff,key(H[j],R[j])+delta); // undo the block, on the translated board
    const f=sign*(u?H[j]:R[j]), lane=(u?R[j]:H[j])*4+mod(f);
    first.set(lane,Math.min(first.get(lane)??Infinity,f));
  }
  for (const k of diff) {
    const [h,r]=unkey(k);
    const f=sign*(u?h:r), lane=(u?r:h)*4+mod(f);
    if (first.has(lane) && f>first.get(lane)) return false;
  }
  return true;
}

function run(seed) {
  for (const [h,r] of seed) assert(Number.isInteger(h)&&Number.isInteger(r)&&
    Math.max(Math.abs(h),Math.abs(r))<=CAP && (h+r)%2===0);
  const seedKeys=new Set(seed.map(([h,r])=>key(h,r)));
  assert.equal(seedKeys.size,seed.length);
  const ink=new Set(seedKeys);
  let j=0, hit=-1;
  H[0]=R[0]=A[0]=0;
  for(let t=0;t<CAP;t++) {
    const k=key(H[t],R[t]);
    if (hit<0 && seedKeys.has(k)) hit=t;
    const b=B[t]=flip(ink,k);
    const a=A[t+1]=(A[t]+(b?3:1))%4;
    H[t+1]=H[t]+dh[a];
    R[t+1]=R[t]+dr[a];
    if(!seed.length) {
      if(t+1===T+P) {
        assert.equal(H[t+1]-H[T],4); assert.equal(R[t+1]-R[T],0);
        assert(permanent(t+1,ink));
        return {begin:T,hit};
      }
    } else if(hit>=0) {
      while(j && b!==standard[j]) j=kmp[j-1];
      if(b===standard[j]) j++;
      if(j===P) {
        if(permanent(t+1,ink)) return {begin:t+1-P,hit};
        j=kmp[j-1];
      }
    }
  }
  throw Error('No terminal certificate within replay budget for '+JSON.stringify(seed));
}

run([]);
standard=B.slice(T,T+P);
assert.notEqual(B[T-1],standard[P-1]); // blank onset is sharp
assert.equal((standard.join('')+standard.join('')).indexOf(standard.join(''),1),P);
for(let j=1,k=0;j<P;j++) {
  while(k && standard[k]!==standard[j]) k=kmp[k-1];
  if (standard[k]===standard[j]) k++;
  kmp[j]=k;
}
const blank=Array.from({length:T+P},(_,t)=>[H[t],R[t]]);
function channels(shape) {
  const starts = new Map(), early = new Map();
  for (let t=0;t<T;t++) for(const [i,j] of shape) {
    const h=blank[t][0]-i, r=blank[t][1]-j, k=r*4+mod(h);
    early.set(k,Math.max(early.get(k)??-Infinity,h));
  }
  for (let t=T;t<T+P;t++) for(const [i,j] of shape) {
    const h=blank[t][0]-i, r=blank[t][1]-j, k=r*4+mod(h);
    if(!starts.has(k)) starts.set(k,{h,r,t,far:h,phase:t});
    const a=starts.get(k);
    if(a.h>h) {a.h=h;a.t=t;}
    if(a.far<h) {a.far=h;a.phase=t;}
  }
  for(const [k,a] of starts) {
    const m=(a.far-a.h)/4;
    a.hitBase=a.phase-P*m;
    a.hitFrom=Math.max(m,1+((early.get(k)??-Infinity)-a.h)/4);
  }
  return [...starts.values()];
}

function onset(begin) {
  let q=begin;
  while(q>0 && B[q-1]===standard[((q-1-begin)%P+P)%P]) --q;
  return q;
}

// A cut c separates h<c from h>=c. Crossing tokens are (r,heading) on
// arrival. The heading determines which endpoint of the cut was hit.
// Return the longest consecutive sequence of cuts c,c+4,...,c+4*m with
// equal crossing records. This proves all seeds from depth-m onwards.
function strip(seed,begin,firstPeriodic) {
  const edge=Math.min(...seed.map(([h])=>h));
  if(edge<5)return null;
  const records=Array.from({length:edge+1},()=>[]);
  const dwell=new Int32Array(edge+1);
  function step(h,r,a,t) {
    const c=h+(dh[a]===1?0:1);
    // A passive observer records 0 before onset, then phase 1,...,104.
    // This lets an already permanent highway go through the strips.
    const observer=t<firstPeriodic?0:1+((t-begin)%P+P)%P;
    if (c>=1 && c<=edge) records[c].push((4*r+a)*(P+1)+observer);
    const f=h-dh[a];
    if(f>=1 && f<edge && t<=firstPeriodic)dwell[f]++;
  }
  for(let t=1;t<=begin;t++)step(H[t],R[t],A[t],t);
  const u=H[begin+P]-H[begin], v=R[begin+P]-R[begin];
  // Keep the final mismatching read and the start of the periodic suffix
  // in a retained end region, which need not be the ultimate tail region.
  if(firstPeriodic===0)return null;
  const a0=Math.min(H[firstPeriodic-1],H[firstPeriodic]);
  const a1=Math.max(H[firstPeriodic-1],H[firstPeriodic]);
  let lo=Infinity,hi=-Infinity;
  for(let t=begin;t<begin+P;t++) {lo=Math.min(lo,H[t]);hi=Math.max(hi,H[t]);}
  let copies=0;
  while ((u>0 && lo<edge)||(u<0 && hi>=1)) {
    for(let t=begin+1;t<=begin+P;t++) step(H[t]+u*copies,R[t]+v*copies,A[t],t+P*copies);
    ++copies;lo+=u;hi+=u;
  }
  const words=records.map(w=>w.join(','));
  let best=null;
  for(let c=1;c+4<=edge;c++) {
    const to=Math.min(hi<c?edge:lo,a1<c?edge:a0);
    let end=c;
    while(end+4<=to && words[end+4]===words[c]) end+=4;
    if(end===c)continue;
    assert(records[c].length>0);
    let unit=0, full=0;
    for(let h=c;h<end;h++) {
      full+=dwell[h];
      if(h<c+4)unit+=dwell[h];
    }
    const m=(end-c)/4;
    assert.equal(full,unit*m);
    if(!best||best.m<m) best={c,end,m,crossings:records[c].length,
      side:hi<c?'left':'right',entry:a1<c?'left':'right',slope:unit,trimmed:firstPeriodic-full};
  }
  return best;
}

// Generate all oriented, translation-normalized edge-connected shapes.
function polyominoes(area) {
  let group=new Map([['0,0',[[0,0]]]]);
  for(let k=1;k<area;k++){
    const next=new Map();
    for(const shape of group.values())for(const [x,y] of shape) {
      for(const [a,b] of [[x-1,y],[x+1,y],[x,y-1],[x,y+1]]) {
        if(shape.some(([i,j])=>i===a&&j===b))continue;
        const x0=Math.min(0,a),y0=Math.min(0,b);
        const grown=shape.concat([[a,b]]).map(([i,j])=>[i-x0,j-y0]);
        grown.sort(([i,j],[s,t])=>i-s||j-t);
        next.set(grown.map(v=>v.join(',')).join('/'),grown);
      }
    }
    group=next;
  }
  return group;
}
function ray(shape,ch,depth) {
  const seed=shape.map(([i,j])=>[ch.h+4*depth+i,ch.r+j]);
  const {begin,hit}=run(seed);
  assert(hit>=0 && hit<=ch.t+104*depth);
  if(depth>=ch.hitFrom) assert.equal(hit,ch.hitBase+P*depth);
  const firstPeriodic=onset(begin), bridge=strip(seed,begin,firstPeriodic);
  return {seed,begin,hit,firstPeriodic,bridge,first:bridge?depth-bridge.m:Infinity};
}
function main() {
  const area=Number(process.argv[2]||3), depth=Number(process.argv[3]||64);
  assert(Number.isInteger(area)&&area>=1&&area<=12);
  assert(Number.isInteger(depth)&&depth>=0&&depth<=2000);
  const group=polyominoes(area);
  const aggregate={area,depth,shapes:group.size,rays:0,failures:0,largestInitialIndex:-Infinity,
    latestUncoveredContact:T-1, maxStartTime:0, terminalSides:{},slopes:{},crossingCounts:{}};
  const lines=['shape,h,r,phase,depth,first,hit,hitBase,hitFrom,tail,onset,cut,end,crossings,side,entry,slope,onsetBase,delayBase'];
  for (const [name,points] of group) {
    const shape=points.map(hr);
    const rays=channels(shape), stats={name,rays:rays.length,first:-Infinity,failed:0,slopes:{}};
    for (const ch of rays) {
      const {first,hit,begin,bridge,firstPeriodic}=ray(shape,ch,depth);
      aggregate.rays++;
      if (!bridge) {aggregate.failures++; stats.failed++;console.error('Missing bridge',name,ch,begin);continue;}
      const p=bridge;
      stats.first=Math.max(stats.first,first);
      aggregate.largestInitialIndex=Math.max(aggregate.largestInitialIndex,first);
      if(first>0) {
        const limit=first-1>=ch.hitFrom ? Math.max(ch.hitBase+104*(first-1),ch.t+104*(ch.hitFrom-1))
          : ch.t+104*(first-1);
        aggregate.latestUncoveredContact=Math.max(aggregate.latestUncoveredContact,limit);
      }
      aggregate.maxStartTime=Math.max(aggregate.maxStartTime,begin);
      for(const [dict,key] of [[aggregate.slopes,p.slope],[stats.slopes,p.slope],
        [aggregate.crossingCounts,p.crossings],[aggregate.terminalSides,p.side]]) {
        dict[key]=(dict[key]||0)+1;
      }
      const intercept=firstPeriodic-p.slope*depth;
      assert.equal(p.trimmed,intercept+p.slope*first);
      lines.push(['"'+name+'"',ch.h,ch.r,ch.t-T,depth,first,hit,ch.hitBase,ch.hitFrom,begin,firstPeriodic,
        p.c,p.end,p.crossings,p.side,p.entry,p.slope,intercept,intercept-ch.hitBase].join(','));
    }
    if(area<=4)console.log(JSON.stringify(stats));
  }
  console.log(JSON.stringify(aggregate,null,2));
  if(aggregate.failures) process.exitCode=1;
  else if(process.argv[4])fs.writeFileSync(process.argv[4],lines.join('\n')+'\n');
}
if(require.main===module)main();
function snapshot(seed) {
  const {begin,hit}=run(seed), end=begin+P+1;
  return {begin,hit,onset:onset(begin),h:H.slice(0,end),r:R.slice(0,end),
    a:A.slice(0,end),b:B.slice(0,end-1)};
}
module.exports={channels,polyominoes,hr,xy,ray,run,blank,standard,onset,snapshot};
