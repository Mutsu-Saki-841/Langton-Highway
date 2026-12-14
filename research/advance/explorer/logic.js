/* The computation is independent of the page. QA runs this exact embedded code in Node. */
function createLangtonLab(data) {
  "use strict";
  const {W, R, C} = data;
  const low = data.low.map(row => row.map(BigInt));
  const short = data.short.map(list => list.map(row => row.map(BigInt)));
  const profiles = data.profiles.map(row => row.map(BigInt));
  const levels = data.index.map(row => row.map((n, i) => i === 0 || i % 2 ? BigInt(n) : n));
  const coeff = Object.fromEntries(Object.entries(data.coef).map(([r,row]) => [r,row.map(BigInt)]));
  const directions = [[0,1],[1,0],[0,-1],[-1,0]];
  const phases = new Map();
  for (let j=0; j<104; j++) {
    const key = (W+W).slice(j,j+9);
    if (!phases.has(key)) phases.set(key,[]);
    phases.get(key).push(j);
  }
  const maximum = (a,b) => a > b ? a : b;
  const minimum = (a,b) => a < b ? a : b;
  // JavaScript truncates division toward zero. Python's // rounds down.
  const divFloor = (n,d) => n >= 0n ? n/d : -((-n+d-1n)/d);
  const coord = (x,y) => x+","+y;

  function parseInteger(text, lo = 0n) {
    // Map only fullwidth decimal digits and commas. General NFKC would
    // silently misread a pasted 10²⁴ as the ordinary decimal 1024.
    let s = String(text).trim().replace(/[０-９]/g,
      ch => String.fromCharCode(ch.charCodeAt(0)-0xFEE0)).replace(/，/g,",");
    if (/^[0-9]{1,3}(?:,[0-9]{3})+$/.test(s)) s = s.replace(/,/g,"");
    if (!/^[0-9]+$/.test(s)) throw new RangeError("请输入十进制整数");
    const v = BigInt(s);
    if (v < lo) throw new RangeError("最小值为 "+lo);
    return v;
  }

  function onset(m) {
    if (m < 0n) throw new RangeError("m");
    if (m < 11n) return null;
    const odd = m%2n !== 0n;
    return {m, odd, E:12n*m-(odd?97n:106n), prefix:odd?"":"011", copies:(m-9n)/2n};
  }
  function advance(x,y,h,b) {
    const a = (h+1-2*b+4)%4;
    return [x+directions[a][0],y+directions[a][1],a];
  }

  function trace(m) {
    const state = onset(m);
    if (!state || m > 512n) throw new RangeError("drawing range");
    const pre = state.prefix + R.repeat(Number(state.copies)) + C;
    const E = pre.length, limit = E+208;
    if (BigInt(E)!==state.E || pre.at(-1)===W.at(-1)) throw new Error("onset mismatch");
    // Reconstruct required input colours at first visits, using only the prefix and one W.
    const seen = new Set(), seed = [];
    let x=0,y=0,h=0;
    for (const ch of pre+W) {
      const b = Number(ch), z = coord(x,y);
      if (!seen.has(z)) {
        seen.add(z);
        if (b) seed.push([x,y]);
      }
      [x,y,h] = advance(x,y,h,b);
    }
    seed.sort((a,b) => a[0]-b[0] || a[1]-b[1]);
    if (BigInt(seed.length)!==m) throw new Error("seed mass mismatch");
    // Run the unmodified ant on that input; the displayed turns come from this run.
    const board = new Set(seed.map(([i,j]) => coord(i,j)));
    const visits = [];
    let bits = "";
    x=0; y=0; h=0;
    for (let i=0; i<=limit+8; i++) {
      const z=coord(x,y), b=Number(board.has(z));
      visits.push([x,y,h,b,board.size]);
      bits += String(b);
      if (b) board.delete(z); else board.add(z);
      [x,y,h]=advance(x,y,h,b);
    }
    if (bits!==pre+W+W+W.slice(0,9)) throw new Error("trace disagrees with witness");
    for (let i=0; i<=limit; i++) {
      if (!phases.has(bits.slice(i,i+9))) throw new Error("illegal nine-bit window");
    }
    return {m, E, limit, seed, bits, visits};
  }

  function X(B) { return [0x453An,425n-2n*B,454n-2n*B,0n]; }
  function xValue(B,r) {
    if (B<225n || r<5n) throw new RangeError("X domain");
    if (r===5n) return B;
    if (r>=104n) return minimum(220n*B-37653n,116n*B+r-14489n);
    const [d,c]=coeff[r.toString()];
    return d*B+c;
  }
  function cap(v,r) {
    if (r>=104n) return maximum(divFloor(v+37653n,220n),divFloor(v-r+14489n,116n));
    const [d,c]=coeff[r.toString()];
    return divFloor(v-c,d);
  }
  function show(value,N5,key,r,kind="finite comparison") {
    let [m,x,y,n]=key;
    if (n<0n) n=4n+maximum(0n,divFloor(r-21n+103n,104n));
    return {value,N5,mask:"0x"+m.toString(16).toUpperCase().padStart(4,"0"),
            x:x-2n*n,y:y-2n*n,case:kind};
  }
  function profileValue(row,r) {
    let v=row[5]+row[6]*r;
    for (let j=7; j<row.length; j+=2)
      if (row[j]>=r) v -= row[j+1]*(row[j]-r+1n);
    return v;
  }
  function lastAtMost(list, k) {
    let i=0, j=list.length;
    while (i<j) {
      const mid=(i+j)>>1;
      if (list[mid][0]<=k) i=mid+1; else j=mid;
    }
    if (!i) throw new Error("table uncovered");
    return list[i-1];
  }
  function residual(B,r) {
    if (r<6n) throw new RangeError("length");
    if (r<20n) {
      const [f,v,...key]=lastAtMost(short[Number(r-6n)],B);
      return {f,v,key};
    }
    const deck=lastAtMost(levels,B);
    let uid=deck[2];
    for (let i=3; i<deck.length && deck[i]<=r; i+=2) uid=deck[i+1];
    const row=profiles[uid];
    return {f:row[0],v:profileValue(row,r),key:row.slice(1,5)};
  }
  function solve(B,r) {
    if (r<=4n) return show(0n,0n,low[0],r,"all feasible placements");
    if (r===5n) return show(B,B,B<225n?low[Number(B)]:X(B),r,"exact cost");
    if (B>=3823n && r>=104n) {
      const diff=5n*r-116n*B+163567n;
      if (diff<0n) return show(xValue(B,r),B,X(B),r,"unique X");
      const n=maximum(0n,divFloor(r-1888n+103n,104n));
      const out=show(6n*r+149078n,3823n,[0x597Fn,-140n,-123n,n],r,
                     diff===0n?"X and Y ray":"Y ray");
      out.minimum_Y_index=n;
      out.all_Y_indices_from_minimum=true;
      if (diff===0n) out.also_X=show(xValue(B,r),B,X(B),r,"X");
      return out;
    }
    const {f,v,key}=residual(B,r);
    if (B>=225n) {
      const a=xValue(B,r);
      if (v<a) return show(a,B,X(B),r,"unique X");
      if (v===a) return {...show(a,B,X(B),r,"X and at least one other"),
                         example_tie:show(v,f,key,r)};
    }
    return show(v,f,key,r,"one optimizer");
  }
  function query(B,r) {
    if (B<0n || r<1n) throw new RangeError("query bounds");
    return {budget:B,r,...solve(B,r)};
  }
  function yMember(result,n) {
    if (!result.all_Y_indices_from_minimum || n<result.minimum_Y_index)
      throw new RangeError("Y index out of range");
    return {...result,x:-140n-2n*n,y:-123n-2n*n};
  }
  function points(placement) {
    const mask=Number.parseInt(placement.mask,16), out=[];
    for (let i=0;i<16;i++)
      if ((mask>>i)&1) out.push([placement.x+BigInt(i%4),placement.y+BigInt(i>>2)]);
    return out;
  }
  function threshold(r,unique=true) {
    if (r<6n) throw new RangeError("threshold domain");
    const strict=unique?0n:1n;
    if (r>=55981n) return (5n*r+163567n-strict)/116n+1n;
    let last=224n;
    const deck=r<20n?short[Number(r-6n)]:profiles;
    for (const row of deck) {
      const v=r<20n?row[1]:profileValue(row,r);
      const bad=cap(v-strict,r);
      if (bad>=row[0] && bad>last) last=bad;
    }
    return last+1n;
  }
  return {parseInteger,onset,trace,query,threshold,yMember,points,xValue,X,residual,
          phases,coord,W,R,C};
}
