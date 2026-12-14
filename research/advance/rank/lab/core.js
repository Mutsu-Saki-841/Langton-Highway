/* Pure offline engine. All query parameters and symbolic coordinates are BigInt. */
function buildThresholdModel(D) {
  "use strict";
  const W = D.W, WW = W+W, zero = 0n;
  const assert = (ok, why) => { if (!ok) throw new Error(why); };
  const phases = new Map(Array.from({length:104}, (_,i) => [WW.slice(i,i+20),i]));
  assert(phases.size === 104, "标准相位表不完整");
  const min = (a,b) => a<b ? a : b;
  const max = (a,b) => a>b ? a : b;
  const cellsBig = sites => sites.map(([x,y])=>[BigInt(x),BigInt(y)]);
  function rotate(x,y,h) {
    return [[x,y],[y,-x],[-x,-y],[-y,x]][h];
  }
  function minimum(m,k) {
    let id = 0, cost = zero;
    if (m>=11n && k>=5n) id=1;
    else if (m===zero || k<5n) cost=BigInt(D.empty[Number(min(k,BigInt(D.empty.length-1)))]);
    else {
      const table = D.tables[Number(m)];
      let i=0, j=table.length;
      while (i+1<j) {
        const r = (i+j)>>1;
        if (BigInt(table[r][0])>k) j=r; else i=r;
      }
      cost = BigInt(table[i][1]);
      id = table[i][2];
    }
    return {cost,id,ref:D.refs[id]};
  }
  function tariffs(k) {
    return D.bridges.map((g,i)=>({
      cost:k<=132n ? BigInt(g.cost[Number(k)]) : k+BigInt(g.b-g.p-1), bridge:g, id:i
    }));
  }
  function prefer(a,b) {
    if (a.cost!==b.cost) return a.cost < b.cost ? -1 : 1;
    return a.size-b.size || a.onset-b.onset || a.t-b.t;
  }
  function bounds(m,k) {
    assert(m>=zero && k>zero, "请输入非负黑格上限和正窗口长度");
    const prices=tariffs(k), low=minimum(m,k), pairs=[];
    let winner=null;
    for (let t=1;t<=Number(min(m,11n));t++) {
      const base=minimum(m-BigInt(t),k);
      const deal=prices.filter(row=>row.bridge.t<=t).sort((a,b)=>
        a.cost!==b.cost ? (a.cost<b.cost?-1:1) : a.bridge.t-b.bridge.t || a.bridge.p-b.bridge.p
      )[0];
      const pair={t,base,deal,cost:base.cost+deal.cost,
        onset:base.ref.u+deal.bridge.b,size:base.ref.cells.length+deal.bridge.t};
      pairs.push(pair);
      if (!winner || prefer(pair,winner)<0) winner=pair;
    }
    const d = winner ? winner.cost : null;
    assert(d===null || d>=low.cost, "阈值顺序异常");
    // Tie-break by the smallest feasible allowance for the fixed seed.
    if (winner) {
      for (let i=0n;i<=min(11n,m-1n);i++) {
        const base=minimum(i,k), deal=pairs[Number(min(11n,m-i))-1].deal;
        if (base.cost + deal.cost === d) {
          winner={t:deal.bridge.t,base,deal,cost:d,
            size:base.ref.cells.length+deal.bridge.t,allowance:i};
          break;
        }
      }
      assert(winner.allowance!==undefined && pairs[winner.t-1].cost===d, "临界构造选择异常");
    }
    return {m,k,b:low.cost,d,low,pairs,winner};
  }
  function regime(query,B) {
    const {m,k,b,d}=query;
    if (B<b) return "none";
    if (d!==null && B>=d) return "delay";
    if (m===zero || k>=9n || k<=4n || D.classified.includes(Number(k))) return "finite";
    return "conditional";
  }
  function finite(query,B) {
    const {m,k}=query, state=regime(query,B);
    if (state==="none") return {count:0,e:null};
    if (state!=="finite") return null;
    if (m===zero) return {count:1,e:9977n};
    if (k>=5n && k<=8n) {
      let count=0,e=0,row=null;
      for (const item of D.census[Number(k)]) {
        const [sites,cost,n,t] = item;
        if (BigInt(sites)<=m && BigInt(cost)<=B) {
          count+=n; e=Math.max(e,t);
          if (item.length===6 && (!row || t>row[3])) row=item;
        }
      }
      assert(count>0 && row && row[3]===e,"有限读数分类与阈值不符");
      return {count,e:BigInt(e),row};
    }
    if (k>=9n && B===zero) {
      return {count:null,e:k>=13n ? 0n : 12n*m-(m%2n ? 97n : 106n)};
    }
    return null;
  }
  function latest(query,B) {
    const {m,k}=query, f=finite(query,B);
    if (!f || !f.e || !m) return null;
    let cells, phase, prefix=null, cost=0n;
    if (f.row) {
      const [a,b,n,t,p,s]=f.row;
      cells=s;phase=p;cost=BigInt(b);
    } else {
      if (m>512n || k<9n || k>=13n) return null;
      // The exact zero-defect extremizer in the nine-to-twelve range.
      prefix=(m%2n ? "" : "011")+"000011000011011000011011".repeat(Number((m-9n)/2n))+"00001100001";
      phase=0; cells=[];
      const seen=new Set(), dirs=[[0,1],[1,0],[0,-1],[-1,0]];
      let x=0,y=0,h=0;
      for (const c of prefix+W) {
        const z=x+","+y;
        if (!seen.has(z) && c==="1") cells.push([x,y]);
        seen.add(z);
        h=(h+(c==="1"?3:1))%4;
        x+=dirs[h][0];y+=dirs[h][1];
      }
      assert(BigInt(cells.length)===m && BigInt(prefix.length)===f.e,"零缺陷极值构造不一致");
    }
    return {m,k,delay:false,latest:true,n:zero,base:{cells,w:prefix,e:Number(f.e),p:phase},
      cost,old:cellsBig(cells),extra:[],e:f.e,phase,split:null};
  }
  function witness(query,delay,n=0n) {
    const {m,k,winner,low}=query;
    assert(n>=zero,"周期数必须非负");
    if (!delay || !winner) {
      const r=low.ref;
      return {m,k,delay:false,n:zero,base:r,cost:low.cost,old:cellsBig(r.cells),extra:[],
        e:BigInt(r.e),phase:r.p,split:null};
    }
    const {base,deal}=winner, r=base.ref, g=deal.bridge;
    // The first change must occur at least k-1 steps after the old entry.
    // The independent height test in build.py provides a second lower bound.
    const r0=max(BigInt(r.safe),(k+103n)/104n), rounds=r0+n;
    const anchor=BigInt(r.u)+104n*rounds;
    const [dx,dy]=rotate(-2n,2n,r.h);
    const x=BigInt(r.x)+rounds*dx, y=BigInt(r.y)+rounds*dy;
    const extra=cellsBig(g.delta).map(([u,v])=>{
      const [a,b]=rotate(u,v,r.h);
      return [x+a,y+b];
    });
    const e=anchor+BigInt(g.b);
    const phase=((g.q-g.p-g.a.length+g.b)%104+104)%104;
    return {m,k,delay:true,n,base:r,g,pair:winner,old:cellsBig(r.cells),extra,
      r0,rounds,anchor,x,y,dx,dy,cost:winner.cost,e,phase,split:anchor+BigInt(g.p)};
  }

  function defects(w,e,p,k) {
    const starts=[];
    if (k<=4n) return starts;
    if (k<20n) {
      const span=Number(k);
      for (let i=0;i<e;i++) if (!WW.includes(w.slice(i,i+span))) starts.push(i);
    } else {
      // A legal 20-word fixes a unique phase. Extend to the right only
      // while the next 20-window is legal in the successive phase.
      let next=p, len=Infinity;
      const cut=Number(min(k,BigInt(e+21)));
      for (let i=e-1;i>=0;i--) {
        const f=phases.get(w.slice(i,i+20));
        len=f===undefined ? 0 : (next===(f+1)%104 ? len+1 : 20);
        if (len<cut) starts.push(i);
        next=f;
      }
      starts.reverse();
    }
    return starts;
  }
  function play(rec) {
    const {base,k}=rec;
    if (rec.e>40000n) return null;
    const e=Number(rec.e), last=e+208, total=last+106;
    const initial=[...rec.old,...rec.extra].map(([x,y])=>[Number(x),Number(y)]);
    const initialKeys=initial.map(p=>p.join(","));
    const tape=new Set(initialKeys);
    assert(tape.size===initial.length && BigInt(initial.length)<=rec.m,"初始黑格数量不符");
    let x=0,y=0,h=0;
    const X=new Int32Array(total),Y=new Int32Array(total),H=new Uint8Array(total);
    const mass=new Uint32Array(total), bits=[];
    const pos=[[0,1],[1,0],[0,-1],[-1,0]];
    for (let i=0;i<total;i++) {
      X[i]=x;Y[i]=y;H[i]=h;mass[i]=tape.size;
      const key=x+","+y, black=tape.has(key);
      bits.push(black?"1":"0");
      if (black) tape.delete(key); else tape.add(key);
      h=(h+(black?3:1))%4;
      x+=pos[h][0];y+=pos[h][1];
    }
    const w=bits.join("");
    if (rec.latest && base.w===null) base.w=w.slice(0,e);
    let target=base.w;
    if (rec.delay) {
      const g=rec.g;
      target+=W.slice(base.p,base.p+base.u-base.e)+W.repeat(Number(rec.rounds));
      target+=W.slice(0,g.p)+g.a+W.slice(g.q)+W.repeat(5);
    } else target+=W.slice(base.p)+W.repeat(5);
    assert(w===target.slice(0,total), "真实读数和构造不一致");
    assert(w.slice(e,e+104)===WW.slice(rec.phase,rec.phase+104) &&
      (!e || w[e-1]!==W[(rec.phase+103)%104]), "永久入轨位置不一致");
    const bad=defects(w,e,rec.phase,k);
    assert(BigInt(bad.length)===rec.cost,"窗口计数不一致");
    return {initial,initialKeys,X,Y,H,mass,w,e,bad,badSet:new Set(bad),last};
  }
  function critical(k) {
    if (k>=9n) return null;
    return k<=4n ? 1 : [4,6,14,16][Number(k)-5];
  }
  return Object.freeze({W,minimum,tariffs,bounds,regime,finite,latest,witness,play,critical});
}
