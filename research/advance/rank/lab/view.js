(() => {
"use strict";
const by = id => document.getElementById(id);
const put = (id, text) => { by(id).textContent = text; };
const show = (id, visible) => { by(id).hidden=!visible; };
const press = (id, on) => by(id).setAttribute("aria-pressed",String(on));
function fatal(e) {
  show("fatal",true);
  put("fatal","页面核验中止，请重新打开完整的 HTML 文件。"+(e?.message || e || ""));
}
window.addEventListener("error",ev=>fatal(ev.error || ev.message));
const data = JSON.parse(by("rank-data").textContent);
const lab = buildThresholdModel(data);
const W=lab.W, heading=["北","东","南","西"];
const state={m:16n,k:8n,B:0n,n:0n,mode:"delay",focus:true,t:0};
let query, latestRec, profile=[], rec, game, active, extra, seen, pos=0;
let ticker=0, chartInfo=null, boxInfo=null, redraw=0;
const fmt = n => n===null ? "∞" : n.toString().replace(/\B(?=(\d{3})+(?!\d))/g,",");
function short(n,len=9) {
  if (n===null) return "∞";
  const s=n.toString(), abs=s.replace(/^-/,"");
  if(abs.length<=len) return fmt(n);
  return (n<0n?"−":"")+abs.slice(0,3)+"…"+abs.slice(-3)+"（"+abs.length+" 位）";
}
const coord = p => "("+p[0]+", "+p[1]+")";
const getNote = n => n===null ? "∞" : n.toString();
function bigLabel(id,n) {
  const text=getNote(n);
  if (text.length>9) {
    put(id,text.slice(0,3)+"…"+text.slice(-3));
    const span=document.createElement("small");
    span.textContent="共 "+text.length+" 位";
    by(id).append(span);
  } else put(id,fmt(n));
  by(id).title=text;
  by(id).classList.toggle("long",getNote(n).length>6);
}
function prettyRange(id) {
  const el=by(id);
  const frac=(+el.value-(+el.min))/(+el.max-(+el.min));
  el.style.setProperty("--pos",String(100*frac)+"%");
}
function setRange(id,n) {
  const el=by(id);
  el.value = n>BigInt(el.max) ? el.max : n.toString();
  prettyRange(id);
}
function parseNumber(raw) {
  const s=raw.trim().replace(/[０-９]/g,c=>String(c.charCodeAt(0)-65296)).replaceAll("，",",");
  if (!/^(?:\d+|\d{1,3}(?:,\d{3})+)$/.test(s)) return null;
  return BigInt(s.replaceAll(",",""));
}
function sync() {
  for (const id of ["m","k","B"]) {
    const el=by(id);
    if (el!==document.activeElement || parseNumber(el.value)!==state[id]) el.value=String(state[id]);
    el.title=String(state[id]);
    el.removeAttribute("aria-invalid");
  }
  show("error",false);
  setRange("mr",state.m); setRange("kr",state.k);
  by("setD").disabled=!state.m;
  document.querySelectorAll("[data-case]").forEach(el=>{
    el.setAttribute("aria-pressed",String(el.dataset.case===[state.m,state.k,state.B].join(",")));
  });
}
function parseFields() {
  let problem=false;
  const values={};
  for (const id of ["m","k","B"]) {
    const n=parseNumber(by(id).value);
    const error=n===null || (id==="k" && n<1n);
    by(id).setAttribute("aria-invalid",String(error));
    problem=problem || error; values[id]=n;
  }
  if (problem) {
    show("error",true);
    put("error","m 和 B 请填非负整数，k 请填正整数。下方保留上次有效的计算。");
    return;
  }
  change(values);
}
function change(values,reset=false) {
  const altered=("m" in values && values.m!==state.m)||("k" in values && values.k!==state.k);
  const oldMode=state.mode;
  Object.assign(state,values);
  if (altered || reset) state.n=0n;
  sync();
  query=lab.bounds(state.m,state.k);
  const regime=lab.regime(query,state.B);
  latestRec=lab.latest(query,state.B);
  state.mode=regime==="delay" ? "delay" : latestRec ? "latest" : "base";
  summary(regime);
  profile=Array.from({length:23},(_,i)=>lab.bounds(BigInt(i),state.k));
  chart();
  fees();
  if (!game || !rec || altered || oldMode!==state.mode || reset || state.mode==="latest") example();
  else describe();
}
function summary(kind) {
  const {m,k,B}=state, {b,d}=query;
  by("summary").dataset.state=kind;
  put("given","m = "+short(m)+"  ·  k = "+short(k)+"  ·  B = "+short(B));
  bigLabel("low",b); bigLabel("high",d);
  const cases={
    none:["没有可行初态","任何摆法都至少有 "+short(b)+" 次缺陷。预算还差 "+short(b-B)+" 次。"],
    delay:["入轨时间无上限","允许的初态中，有一系列轨道都能入轨，而且入轨时刻可以任意晚。"],
    finite:["入轨时间有上限","满足预算的无限读数只有有限种，全部最终入轨。"],
    conditional:["已有可行初态","当前预算低于所示延迟构造的门槛。"]
  };
  const small=lab.finite(query,B);
  if (kind==="finite" && small) {
    const msg=small.count===null ? "所有可行初态都从第 "+short(small.e)+" 步或更早开始按标准周期前进。" :
      (m===0n ? "只允许全白棋盘。" : "共有 "+fmt(small.count)+" 种不同的无限读数。")+
        "最晚在第 "+short(small.e)+" 步入轨。";
    cases.finite[1]=m>0n && k>=9n && B===0n ?
      (k>=13n ? "所有符合条件的轨道都从第 0 步开始按标准周期前进。" :
      "最晚在第 "+short(small.e)+" 步入轨。此时有唯一的最晚初态。") : msg;
  }
  if (kind==="delay" && B===0n) cases.delay[1]="即使每个 "+short(k)+" 位窗口都合法，也能让最终入轨的轨道等上任意长的时间。";
  if (kind==="none" && m===0n) cases.none[1]="只允许全白棋盘。它共有 "+fmt(b)+" 次缺陷，超过当前预算。";
  put("status",cases[kind][0]); put("reason",cases[kind][1]);
  const q=lab.critical(k);
  put("thresholdNote",q===null ? "零缺陷时，任何固定的黑格上限都使入轨时间有界。" :
      "零缺陷时，至少需要 "+q+" 格才能任意推迟入轨。");
}
function log1(n) {
  const s=(n+1n).toString();
  return s.length<=15 ? Math.log10(Number(s)) : Math.log10(Number(s.slice(0,15)))+s.length-15;
}
function chart() {
  if (!profile.length) return;
  const svg=by("chart"), w=svg.clientWidth, h=svg.clientHeight;
  if (w<96 || h<64) return;
  const compact=w<428, left=compact?33:45, right=w-(compact?17:22), top=26, bottom=h-27;
  const dx=(right-left)/22, at=Number(state.m>22n?22n:state.m);
  const x=i=>left+i*dx;
  const all=[state.B,...profile.flatMap(q=>[q.b,q.d]).filter(n=>n!==null)];
  const ceiling=all.reduce((a,b)=>a>b?a:b,1n);
  const upper=log1(ceiling);
  const y=n=>bottom-(bottom-top)*log1(n)/upper;
  const parts=[], add=s=>parts.push(s);
  const label=(x,y,b,align="end",cl="")=>add('<text x="'+x+'" y="'+y+'" text-anchor="'+align+'" class="'+cl+'">'+b+'</text>');
  svg.setAttribute("viewBox","0 0 "+w+" "+h);
  label(0,12,compact?"缺陷数 · 压缩刻度":"缺陷数 · log(1 + N)","start");
  label(w-1,12,compact?"点击选 m":"点击任意列调整黑格上限 m");
  add('<rect x="'+(x(at)-dx*.48)+'" y="'+(top-5)+'" width="'+(dx*.96)+'" height="'+(bottom-top+11)+'" rx="5" fill="#dceee3"/>');
  const vals=[0n,1n];
  const stride=Math.max(1,Math.ceil(upper/5));
  for (let e=stride;e<upper && e<=6000;e+=stride) vals.push(10n**BigInt(e));
  let last=h+20;
  for (const n of vals) {
    const row=y(n);
    if (last-row<12.2) continue;
    last=row;
    add('<path d="M'+left+' '+row+'H'+right+'" stroke="#dce6dd" stroke-width="1"/>');
    const s=n.toString();
    label(left-8,row+4,s.length<=3 ? s : s.length===4?"1k":"1e"+(s.length-1));
  }
  const budget=y(state.B);
  add('<path d="M'+(left-4)+' '+budget+'H'+(right+4)+'" stroke="#748b87" stroke-width="1.6" stroke-dasharray="5 4"/>');
  const ticks=compact ? [0,4,8,12,16,19,22] : [0,2,4,6,8,10,12,14,16,18,20,22];
  const gap=compact?17:20;
  ticks.filter(i=>i!==at && Math.abs(i-at)*dx>=gap).forEach(i=>label(x(i),h-4,i===22?"22+":i,"middle"));
  label(x(at),h-4,at===22?"22+":at,"middle","selected");
  add('<path d="M'+x(at)+' '+(top-5)+'V'+(bottom+5)+'" stroke="#6da699" stroke-width="1.2"/>');
  const line=(key,start,color)=>{
    const pts=profile.slice(start).map((q,j)=>x(j+start)+","+y(q[key])).join(" ");
    add('<polyline points="'+pts+'" fill="none" stroke="'+color+'" stroke-linejoin="round" stroke-width="2.15"/>');
  };
  line("b",0,"#126b69"); line("d",1,"#ca592c");
  for (let i=0;i<=22;i++) {
    const a=x(i), r=i===at?5:compact?3.1:3.7, q=profile[i];
    const same=q.d!==null && Math.abs(y(q.b)-y(q.d))<3;
    add('<circle cx="'+a+'" cy="'+y(q.b)+'" r="'+(r+(same?1.4:0))+'" fill="#126b69" stroke="#fffefa" stroke-width="1.1"/>');
    if (i) {
      const dr=r*(same?.98:1.22);
      add('<path d="M'+a+' '+(y(q.d)-dr)+'l'+dr+' '+dr+'l-'+dr+' '+dr+'l-'+dr+' -'+dr+'Z" fill="#d15b26" stroke="#fffefa" stroke-width=".9"/>');
    }
  }
  add('<path id="markColumn" visibility="hidden" stroke="#456c68" stroke-dasharray="3 3" stroke-width="1.25"/>');
  svg.innerHTML=parts.join("");
  chartInfo={left,dx,top,bottom};
  show("tooltip",false);
}
function column(ev) {
  const x=ev.clientX-by("chart").getBoundingClientRect().left;
  return Math.max(0,Math.min(22,Math.round((x-chartInfo.left)/chartInfo.dx)));
}
function chartHover(ev) {
  if (!chartInfo || ev.pointerType==="touch") return;
  const i=column(ev),q=profile[i], x=chartInfo.left+chartInfo.dx*i;
  const tip=by("tooltip"),mark=by("markColumn");
  mark.setAttribute("d","M"+x+" "+chartInfo.top+"V"+chartInfo.bottom);
  mark.setAttribute("visibility","visible");
  put("tooltip","黑格上限 "+i+(i===22?" 及以上":"")+"\n最少缺陷 "+short(q.b)+"\n延迟临界 "+short(q.d));
  show("tooltip",true);
  tip.style.left=Math.max(0,x+(x+tip.offsetWidth+14>by("chart").clientWidth?-tip.offsetWidth-10:10))+"px";
  tip.style.top="32px";
}
function table(head,rows) {
  return "<table><thead><tr>"+head.map(x=>"<th>"+x+"</th>").join("")+"</tr></thead><tbody>"+
    rows.map(([cl,...cols])=>'<tr class="'+cl+'">'+cols.map(x=>"<td>"+x+"</td>").join("")+"</tr>").join("")+"</tbody></table>";
}
function fees() {
  const {pairs,winner,d}=query;
  if (!winner) {
    put("decomp","没有可预留的黑格。此时 d = ∞，只有全白棋盘。");
    put("fees","");return;
  }
  by("fees").innerHTML=table(["预留 t","原有缺陷","新增缺陷","合计"],pairs.map(q=>[
    q.t===winner.t?"active":q.cost===d?"best":"", q.t,fmt(q.base.cost),fmt(q.deal.cost),fmt(q.cost)
  ]));
  put("decomp","当前选用 t = "+winner.t+"。原有 "+short(winner.base.cost)+" 次，加上 "+short(winner.deal.cost)+" 次，合计 "+short(d)+" 次。"+(pairs.filter(q=>q.cost===d).length>1?"其余浅绿行也达到这一阈值。":""));
}
function describe() {
  const family=rec.delay, within=rec.cost<=state.B;
  show("latestMode",!!latestRec);
  press("baseMode",!family && !rec.latest); press("delayMode",family);press("latestMode",!!rec.latest);
  by("delayMode").disabled=!query.winner;
  show("cycles",family);show("extraLabel",family);show("splitRow",family);
  show("live",!!game);show("static",!game);show("zoom",!!game);
  show("atSplit",family);show("antLabel",!!game);
  put("exampleName",family?"让偏离发生在更远处":rec.latest?"达到最晚入轨时刻":"达到最少缺陷的一个初态");
  put("complies",within?"符合当前预算":"超过当前预算");
  by("complies").classList.toggle("excess",!within);
  bigLabel("entry",rec.e);bigLabel("actual",rec.cost);
  put("phase",rec.phase+"（从 0 起）");
  put("sites",family ? rec.old.length+" 格固定 ＋ "+rec.extra.length+" 格移动" : rec.old.length+" 格");
  put("verified",game?"已逐步核对读数与缺陷数":"按精确公式计算");
  if (family) {
    const {pair,g}=rec;
    put("split","第 "+short(rec.split)+" 步");
    put("exampleWhy","先让蚂蚁按标准周期前进。把 "+g.t+" 个黑格放在前方，改变它的读数。原有 "+short(pair.base.cost)+" 次缺陷，新增 "+short(pair.deal.cost)+" 次。");
    const nInput=by("nval");
    if(nInput!==document.activeElement || parseNumber(nInput.value)!==state.n) nInput.value=String(state.n);
    nInput.title=String(state.n);
    nInput.removeAttribute("aria-invalid");show("nError",false);
    setRange("nr",state.n);
    put("affine","每次将新增黑格平移 "+coord([rec.dx,rec.dy])+"，入轨就晚 104 步，缺陷总数不变。");
    put("overlap",rec.e<rec.split ?
      "入轨早于偏离 "+fmt(rec.split-rec.e)+" 步。新旧两个标准相位在这段时间读到相同的位。" :
      (rec.e===rec.split ? "首次偏离时，读数已接上另一个标准相位。" :
      "偏离后再过 "+fmt(rec.e-rec.split)+" 步，读数就会永久重复标准词。"));
  } else if (rec.latest) {
    put("exampleWhy",state.k<9n ?
      "逐一比较预算内的不同读数后，取达到最晚入轨时刻的一个初态。点“入轨点”可直接查看标准周期的起点。" :
      "当前要求零缺陷。把所有允许的黑格放在这些位置，入轨时刻达到上界。固定原点与朝向后，达到上界的初态唯一。");
    put("overlap","切到“推迟入轨”可对照预算达到 d 时的构造。它需要更多缺陷。");
  } else {
    put("exampleWhy",!rec.old.length ?
      "全白棋盘从第 9,977 步起永久进入标准周期。此例不需要放置任何黑格。" :
      rec.e===0n ? "这 11 个黑格让蚂蚁从第一步就读到标准词的相位 4，任意长度的窗口都合法。" :
      "初始黑格按给出的坐标放置。这组初态在黑格上限内达到最少缺陷数，它的入轨时刻仅代表这个例子。");
    put("overlap",query.winner ?
      "切换到“推迟入轨”，可以查看达到临界值 d 的构造。两个样例的初态可能不同。" :
      "黑格上限为 0，只能选择全白棋盘，无法构造任意长的延迟。");
  }
  if (!game) put("static","本例的入轨时刻超过 40,000 步。这里分开画出初态的两组黑格，省略中间的距离。完整坐标和压缩读数可在记录中查看。");
}
function example(remember=false) {
  stop();
  const old=rec, moment=state.t;
  rec=state.mode==="latest" ? latestRec : lab.witness(query,state.mode==="delay",state.n);
  game=lab.play(rec);
  if (game) {
    active=new Set(game.initialKeys);
    extra=new Set(rec.extra.map(p=>p.join(",")));
    seen=new Map();
    for (let i=0;i<=game.last;i++) {
      const id=game.X[i]+","+game.Y[i];
      if (extra.has(id) && !seen.has(id)) seen.set(id,i);
    }
    pos=0;
    by("time").max=game.last;
    put("length",fmt(game.last));
    let t=rec.delay ? Number(rec.split) : 0;
    if (remember && old?.delay && old.e<=40000n) {
      if (moment===0) t=0;
      else if (moment>=Number(old.e)-104) t=Number(rec.e)+(moment-Number(old.e));
      else t=moment;
    } else state.focus=rec.delay;
    seek(t);
  }
  describe();
  schedule();
}
const keyAt = j=>game.X[j]+","+game.Y[j];
function toggleSite(i) {
  const p=keyAt(i);
  if (!active.delete(p)) active.add(p);
}
function seek(t) {
  if (!game) return;
  t=Math.min(game.last,Math.max(0,t|0));
  while (pos<t) toggleSite(pos++);
  while (pos>t) toggleSite(--pos);
  if (active.size!==game.mass[t]) throw new Error("当前棋盘质量不一致");
  state.t=t;
  setRange("time",BigInt(t)); put("step",fmt(t));
  by("prev").disabled=t===0; by("next").disabled=t===game.last;
  put("place",coord([game.X[t],game.Y[t]])+"  · 朝"+heading[game.H[t]]+" · "+fmt(active.size)+" 黑格");
  const width=state.k>20n ? 20 : Number(state.k);
  put("bits",game.w.slice(t,t+width)+(state.k>20n?"…":""));
  by("bits").title="从当前步起的窗口"+(state.k>20n?"，仅显示前 20 位":"");
  const bad=game.badSet.has(t);
  by("flag").classList.toggle("bad",bad);
  const rank=bad ? game.bad.indexOf(t)+1 : 0;
  put("flag",bad?"缺陷 "+fmt(rank)+"/"+fmt(game.bad.length):t===game.e?"入轨点":t>game.e?"已入轨":"窗口合法");
  show("fault",game.bad.length>0);
  put("fault",bad&&game.bad.length>1 ? "下一处" : "定位缺陷");
  by("fault").disabled=bad && game.bad.length===1;
  schedule();
}
function stop() {
  if (ticker) cancelAnimationFrame(ticker);
  ticker=0;
  by("play").setAttribute("aria-label","播放");
  by("play").querySelector("use").setAttribute("href","#playicon");
}
function play() {
  if (!game) return;
  if (ticker) return stop();
  if (state.t===game.last) seek(0);
  by("play").setAttribute("aria-label","暂停");
  by("play").querySelector("use").setAttribute("href","#stopicon");
  let last=performance.now();
  function tick(now) {
    if (!game) return stop();
    const elapsed=now-last;
    if (elapsed>=45) {
      const steps=game.e-state.t>260 ? Math.max(1,Math.floor(elapsed/5)) : 1;
      seek(state.t+steps);last=now;
      if (state.t===game.last) return stop();
    }
    ticker=requestAnimationFrame(tick);
  }
  ticker=requestAnimationFrame(tick);
}
function schedule() {
  if (!redraw) redraw=requestAnimationFrame(()=>{ redraw=0; paint(); });
}
function grid(ctx,width,height,points,focus=false) {
  let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
  for(const [x,y] of points) {
    x0=Math.min(x0,x);x1=Math.max(x1,x);
    y0=Math.min(y0,y);y1=Math.max(y1,y);
  }
  const scale=focus ? Math.min(25,width/17,height/14) :
    Math.min(33,(width-20)/(x1-x0+4),(height-20)/(y1-y0+4));
  const X=x=>width/2+(x-(x0+x1)/2)*scale;
  const Y=y=>height/2-(y-(y0+y1)/2)*scale;
  const shape=(x,y,color)=>{
    const size=Math.max(1.4,scale*(scale<6?.93:.87));
    ctx.fillStyle=color;
    ctx.fillRect(X(x)-size/2,Y(y)-size/2,size,size);
  };
  if (scale>5) {
    const gx=Math.round(X(0)+scale*.5), gy=Math.round(Y(0)+scale*.5);
    ctx.lineWidth=1;ctx.strokeStyle=scale>10?"#e4ece7":"#f1f4ef";ctx.beginPath();
    for(let x=(gx%scale+scale)%scale; x<width; x+=scale) { ctx.moveTo(x,0);ctx.lineTo(x,height); }
    for(let y=(gy%scale+scale)%scale; y<height; y+=scale) { ctx.moveTo(0,y);ctx.lineTo(width,y); }
    ctx.stroke();
  }
  ctx.strokeStyle="#bfd3c9";ctx.lineWidth=1;ctx.beginPath();
  if (X(0)>=0 && X(0)<=width) { ctx.moveTo(X(0),0);ctx.lineTo(X(0),height); }
  if (Y(0)>=0 && Y(0)<=height) { ctx.moveTo(0,Y(0));ctx.lineTo(width,Y(0)); }
  ctx.stroke();
  return {X,Y,scale,shape,
    coord:(x,y)=>[Math.round((x-X(0))/scale),Math.round((Y(0)-y)/scale)]};
}
function paintStatic(ctx,w,h) {
  const mid=w/2;
  ctx.fillStyle="#edf3ee";ctx.fillRect(mid,0,1,h);
  for(let i=0;i<2;i++) {
    const group=i?rec.extra:rec.old;
    const sites=group.map(([x,y])=>i ? [Number(x-rec.x),Number(y-rec.y)] : [Number(x),Number(y)]);
    ctx.save();ctx.translate(mid*i,0);
    ctx.fillStyle="#44635f";ctx.textAlign="center";ctx.font="12px sans-serif";
    ctx.fillText((i?"新增":"原有")+" "+group.length+" 格",mid/2,20);
    ctx.translate(0,33);
    ctx.beginPath();ctx.rect(0,0,mid,h-33);ctx.clip();
    const g=grid(ctx,mid,h-33,sites.concat([[0,0]]));
    for(const [x,y] of sites) g.shape(x,y,i?"#da6c34":"#204447");
    ctx.restore();
  }
}
function paint() {
  if (!rec) return;
  show("hover",false); boxInfo=null;
  press("fit",!state.focus);press("follow",state.focus);
  const el=by("board"), w=el.clientWidth, h=el.clientHeight;
  if (!w || !h) return;
  const r=Math.min(3,window.devicePixelRatio||1);
  el.width=Math.round(w*r); el.height=Math.round(h*r);
  const ctx=el.getContext("2d");
  ctx.setTransform(el.width/w,0,0,el.height/h,0,0);
  ctx.fillStyle="#fff";ctx.fillRect(0,0,w,h);
  if(!game) { paintStatic(ctx,w,h);return; }
  const t=state.t, x=game.X[t], y=game.Y[t];
  const fit=state.focus ? [[x,y]] : [[0,0],[x,y], ...game.initial];
  if (!state.focus) {
    for(const cell of active) fit.push(cell.split(",").map(Number));
  }
  const g=grid(ctx,w,h,fit,state.focus);
  boxInfo=g;
  for(const key of active) {
    const [u,v]=key.split(",").map(Number);
    if (g.X(u)<-g.scale || g.Y(v)<-g.scale || g.X(u)>w+g.scale || g.Y(v)>h+g.scale) continue;
    const fresh=extra.has(key) && (!seen.has(key) || t<=seen.get(key));
    g.shape(u,v,fresh?"#da6c34":"#204447");
  }
  if (!state.focus && g.scale<6 && rec.delay) {
    for (const set of [rec.old,rec.extra]) {
      if (!set.length) continue;
      const u=set.reduce((s,p)=>s+Number(p[0]),0)/set.length;
      const v=set.reduce((s,p)=>s+Number(p[1]),0)/set.length;
      ctx.beginPath();ctx.arc(g.X(u),g.Y(v),Math.max(9,g.scale*5),0,2*Math.PI);
      ctx.strokeStyle=set===rec.old?"#2f706b":"#ce6a3b";
      ctx.lineWidth=1;ctx.setLineDash([3,3]);ctx.stroke();ctx.setLineDash([]);
    }
  }
  const tx=g.X(x),ty=g.Y(y), radius=Math.max(7,Math.min(13,g.scale*.61));
  ctx.save();ctx.translate(tx,ty);ctx.rotate(game.H[t]*Math.PI/2);
  ctx.fillStyle="#be3247";ctx.strokeStyle="#fff";ctx.lineWidth=2;ctx.lineJoin="round";
  ctx.beginPath();ctx.moveTo(0,-radius);ctx.lineTo(radius*.78,radius*.8);
  ctx.lineTo(0,radius*.5);ctx.lineTo(-radius*.78,radius*.8);ctx.closePath();
  ctx.fill();ctx.stroke();ctx.restore();
  ctx.fillStyle="#f6faf5e8";ctx.fillRect(8,8,38,22);
  ctx.fillStyle="#56716c";ctx.font='12px sans-serif';ctx.textAlign="left";
  ctx.fillText("↑ 北",14,24);
}
function boardHover(ev) {
  if(!game || !boxInfo || ev.pointerType==="touch") return;
  const rect=by("board").getBoundingClientRect(), x=ev.clientX-rect.left,y=ev.clientY-rect.top;
  const p=boxInfo.coord(x,y), key=p.join(",");
  const tip=by("hover");
  put("hover",coord(p)+" · "+(active.has(key)?"黑":"白")+(key===keyAt(state.t)?" · 蚂蚁":""));
  show("hover",true);
  tip.style.left=Math.max(0,Math.min(rect.width-tip.offsetWidth-4,x+11))+"px";
  tip.style.top=Math.max(0,Math.min(rect.height-tip.offsetHeight-5,y+12))+"px";
}
function record() {
  const {m,k,B}=state, base=rec.base, fin=lab.finite(query,B);
  const rows=[
    "兰顿蚂蚁 · 缺陷与延迟实验室  /  AI 研究稿",
    "从原点朝北出发，东为 x 正方向，北为 y 正方向。第 0 位在第一次转向前读出。",
    "白 0 右转，黑 1 左转，翻色后前进一步。",
    "",
    "黑格上限 m = "+m,
    "窗口长度 k = "+k,
    "缺陷预算 B = "+B,
    "最少缺陷 b = "+query.b,
    "延迟临界 d = "+getNote(query.d),
    "查询结果  "+by("status").textContent
  ];
  if (fin?.count!=null) rows.push("不同可行无限读数  "+fin.count);
  if (fin?.e!=null) rows.push("最晚入轨 E_max = "+fin.e);
  rows.push("",(rec.delay?"延迟入轨样例":"最少缺陷样例")+"  /  "+by("complies").textContent,
    "实际黑格数  "+(rec.old.length+rec.extra.length),
    "样例缺陷 N_k = "+rec.cost,
    "样例入轨 E = "+rec.e,
    "入轨时 W 的相位  "+rec.phase,
    "原有黑格  "+(rec.old.map(coord).join(" ")||"空集"),
    "新增黑格  "+(rec.extra.map(coord).join(" ")||"空集"),
    "完整初态 JSON",
    "["+[...rec.old,...rec.extra].map(p=>"["+p.join(",")+"]").join(",")+"]");
  if (rec.delay) {
    rows.push("","初态分配",
      "固定部分的黑格上限  "+rec.pair.allowance,
      "新增部分的实际黑格数  "+rec.g.t,
      "原有缺陷  "+rec.pair.base.cost,
      "新增缺陷  "+rec.pair.deal.cost,
      "附加周期参数 n = "+rec.n,
      "插入前的完整周期数 R = "+rec.r0+" + n = "+rec.rounds,
      "每增加一周期的平移向量  "+coord([rec.dx,rec.dy]),
      "首次偏离原有轨道  "+rec.split,
      "E(n) = "+(rec.e-rec.n*104n)+" + 104n",
      "首次偏离相位 p = "+rec.g.p+"，返回相位 q = "+rec.g.q);
  }
  rows.push("","压缩读数（相位从 0 数起，区间左闭右开）",
    "W = "+W,
    "P = "+(base.w||"空词"));
  if(rec.delay) {
    rows.push("A = "+(rec.g.a||"空词"),
      "读数 = P · W["+base.p+":"+(base.p+base.u-base.e)+"] · W^"+rec.rounds+
      " · W[0:"+rec.g.p+"] · A · W["+rec.g.q+":104] · W^∞");
  } else rows.push("读数 = P · W["+base.p+":104] · W^∞");
  if (game) {
    rows.push("","逐步重放至第 "+game.last+" 步，再保存窗口前瞻。已核对全部入轨前的窗口。",
      "全部坏窗口起点  "+(game.bad.join(", ")||"无"));
  } else {
    rows.push("","入轨时刻超过回放上限。读数与缺陷数由标准周期接缝的精确公式计算。");
  }
  return rows.join("\n");
}
function modal(content,title) {
  stop();
  for (const id of ["guide","chartTable","exportData"]) show(id,id===content);
  put("modalTitle",title);
  by("modal").showModal();
  by("modal").scrollTop=0;
}
function chartTable() {
  const m=state.m>=22n?22:Number(state.m);
  const text=table(["黑格上限 m","最少缺陷 b","延迟临界 d"],profile.map((q,i)=>[
    i===m?"active":"",'<button data-pick="'+i+'">'+i+(i===22?"+":"")+"</button>",fmt(q.b),fmt(q.d)
  ]));
  by("chartTable").innerHTML="<p>窗口长度 k = "+fmt(state.k)+"。点击第一列可换用该黑格上限。22 格以后两个阈值都不变。</p>"+text;
  modal("chartTable","数值表");
}
function saveRecord() {
  const file=new Blob(["\ufeff"+by("raw").value],{type:"text/plain;charset=utf-8"});
  const url=URL.createObjectURL(file), link=document.createElement("a");
  link.download="langton-thresholds.txt";link.href=url;link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1200);
}
async function copyRecord() {
  try {
    await navigator.clipboard.writeText(by("raw").value);
    put("copyStatus","已复制");
  } catch {
    by("raw").focus();by("raw").select();
    put("copyStatus","已选中，可用系统复制快捷键");
  }
}
for(const id of ["m","k","B"]) {
  by(id).addEventListener("input",parseFields);
  by(id).addEventListener("keydown",ev=>{
    if (ev.key==="Enter") { parseFields(); by(id).blur(); }
    if (ev.key==="Escape") { by(id).blur(); sync(); }
  });
}
for(const id of ["m","k"]) by(id+"r").addEventListener("input",ev=>change({[id]:BigInt(ev.target.value)}));
for(const el of document.querySelectorAll("[data-case]")) el.addEventListener("click",()=>{
  const [m,k,B]=el.dataset.case.split(",").map(BigInt);
  change({m,k,B},true);
});
const click=(id,fn)=>by(id).addEventListener("click",fn);
click("zero",()=>change({B:0n}));
click("setB",()=>change({B:query.b}));
click("setD",()=>{if(query.d!==null) change({B:query.d});});
click("readChart",chartTable);
by("chart").addEventListener("pointermove",chartHover);
by("chart").addEventListener("pointerleave",()=>{
  show("tooltip",false); by("markColumn")?.setAttribute("visibility","hidden");
});
click("chart",ev=>{ if(chartInfo) change({m:BigInt(column(ev))}); });
click("chartTable",ev=>{
  const el=ev.target.closest("[data-pick]");
  if (el) { by("modal").close(); change({m:BigInt(el.dataset.pick)}); }
});
click("baseMode",()=>{ state.mode="base";example(); });
click("latestMode",()=>{ if (latestRec) { state.mode="latest";example(); } });
click("delayMode",()=>{ if (query.winner) { state.mode="delay";example(); } });
by("board").addEventListener("pointermove",boardHover);
by("board").addEventListener("pointerleave",()=>show("hover",false));
click("fit",()=>{ state.focus=false; schedule(); });
click("follow",()=>{ state.focus=true; schedule(); });
by("nr").addEventListener("input",ev=>{ state.n=BigInt(ev.target.value);example(true); });
click("advanceCycle",()=>{ state.n++;example(true); });
by("nval").addEventListener("input",()=>{
  const el=by("nval"),n=parseNumber(el.value);
  if(n===null) { el.setAttribute("aria-invalid","true");show("nError",true);return; }
  state.n=n;example(true);
});
by("nval").addEventListener("keydown",ev=>{
  if(ev.key==="Enter") by("nval").blur();
  if(ev.key==="Escape") {by("nval").blur();describe();}
});
click("fault",()=>{
  if (!game || !game.bad.length) return;
  stop();state.focus=true;seek(game.bad.find(i=>i>state.t)??game.bad[0]);
});
by("time").addEventListener("input",ev=>{ stop();seek(Number(ev.target.value)); });
click("prev",()=>{ stop();seek(state.t-1); });
click("next",()=>{ stop();seek(state.t+1); });
click("play",play);
click("initial",()=>{ stop();state.focus=false;seek(0); });
click("atSplit",()=>{ stop();state.focus=true;seek(Number(rec.split)); });
click("atEntry",()=>{ stop();state.focus=true;seek(game.e); });
click("record",()=>{ by("raw").value=record();put("copyStatus","");modal("exportData","坐标与读数"); });
click("copy",copyRecord);
click("save",saveRecord);
click("help",()=>modal("guide","规则与定义"));
click("close",()=>by("modal").close());
click("modal",ev=>{
  if (ev.target!==by("modal")) return;
  const b=by("modal").getBoundingClientRect();
  if (ev.clientX<b.left || ev.clientX>b.right || ev.clientY<b.top || ev.clientY>b.bottom) by("modal").close();
});
window.addEventListener("resize",()=>{chart(); schedule();});
if ("ResizeObserver" in window) {
  const watch=new ResizeObserver(()=>{chart();schedule();});
  watch.observe(by("chart").parentElement);
  watch.observe(by("board").parentElement);
}
document.addEventListener("visibilitychange",()=>{ if(document.hidden) stop(); });
put("stdWord",W);
put("coverage","所有正窗口长度的可行性和延迟临界都已纳入。五至八位的临界值以下，页面另列出分类得到的读数个数与最大入轨时刻。九位及以上的零缺陷情形也给出最大值。九至十二位的最晚初态可回放到 m = 512，更大 m 仍给出精确值。其余有界情形只说明上界存在。");
change({},true);
})();
