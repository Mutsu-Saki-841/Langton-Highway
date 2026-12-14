(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const all = s => [...document.querySelectorAll(s)];
  const L = createLangtonLab(JSON.parse($("lab-data").textContent));
  const text = (id,v) => {$(id).textContent=String(v);};
  const icon = id => '<svg aria-hidden="true"><use href="#i-'+id+'"/></svg>';
  const pressed = (button,b) => button.setAttribute("aria-pressed",String(!!b));
  const pretty = n => n.toLocaleString("en-US").replace(/^-/, "−");
  const xy = (x,y) => "("+x+", "+y+")";
  const compact = n => {
    const s = String(n);
    return s.length < 9 ? pretty(n) : s.slice(0,3)+"…"+s.slice(-3);
  };
  const headings = ["北","东","南","西"];
  let tab="entry", mass=17n, meta=null, scene=null, t=0, ink=new Map();
  let follow=false, frame=null, tickStart=0, ticks=0, view=null;
  let q=null, choice=0, placement=null, nY=0n, lastThreshold=null, selectedCell=-1;
  const board=$("board"), ctx=board.getContext("2d");
  const play=$("play");

  function activeTab(id) {
    pause();
    tab=id;
    for (const name of ["entry","budget"]) {
      $("tab-"+name).setAttribute("aria-selected",String(name===id));
      $("tab-"+name).tabIndex=name===id?0:-1;
      $(name).hidden=name!==id;
    }
    if (tab==="entry") draw();
    if (tab==="budget" && !q) calculate();
  }
  for (const id of ["entry","budget"]) {
    const b=$("tab-"+id);
    b.onclick=() => activeTab(id);
    b.addEventListener("keydown",e => {
      if (["ArrowLeft","ArrowRight","Home","End"].includes(e.key)) {
        e.preventDefault();
        const next=e.key==="Home"?"entry":e.key==="End"?"budget":(id==="entry"?"budget":"entry");
        activeTab(next); $("tab-"+next).focus();
      }
    });
  }

  function curve(m) {
    const chart=$("curve");
    chart.hidden=typeof m!=="bigint" || m>999n;
    chart.style.display=chart.hidden?"none":"block";
    if (chart.hidden) return;
    const base=m>15n?m-4n:11n, start=Number(L.onset(base).E);
    const pts=[];
    for (let i=0;i<=8;i++) {
      const k=base+BigInt(i);
      pts.push({m:k,x:16+i*15.5,y:75-(Number(L.onset(k).E)-start)*.62});
    }
    const path=pts.map(p=>p.x+","+p.y).join(" ");
    let s='<path d="M8 75H148 M8 46H148 M8 16H148" stroke="#416066" stroke-dasharray="2 4"/>';
    s+='<polyline points="'+path+'" stroke="#85d3bd" stroke-linecap="round" stroke-width="2.1" fill="none"/>';
    for (const p of pts) {
      const hit=p.m===m;
      if (hit) s+='<path d="M'+p.x+' '+(p.y+4)+'V80" stroke="#f49c74" stroke-width="1.2" stroke-dasharray="3 3"/>';
      s+='<circle cx="'+p.x+'" cy="'+p.y+'" r="'+(hit?5.2:2.5)+'" fill="'+(hit?"#ff946c":"#ade3d6")+'" stroke="#173c3e" stroke-width="1.1"><title>m = '+p.m+'，E = '+L.onset(p.m).E+'</title></circle>';
    }
    for (const i of [0,4,8]) {
      const p=pts[i], hit=p.m===m;
      s+='<text x="'+p.x+'" y="95" text-anchor="middle" fill="'+(hit?"#ffc2a0":"#b8d3cf")+'" font-size="10.5">'+p.m+'</text>';
    }
    chart.setAttribute("aria-label","从 m="+base+" 到 "+(base+8n)+" 的最晚入轨时刻");
    chart.innerHTML=s;
  }
  function showFieldError(id, message) {
    $(id).hidden=!message;
    text(id,message||"");
  }
  function motionMode(mode) {
    follow=mode;
    pressed($("fit"),!mode); pressed($("follow"),mode);
    draw();
  }
  function massChanged() {
    pause();
    let issue="";
    try {mass=L.parseInteger($("mass").value);} catch(e) {mass=null; issue=e.message;}
    $("mass").setAttribute("aria-invalid",String(mass===null));
    showFieldError("massError",issue);
    all("[data-m]").forEach(el=>pressed(el,mass===BigInt(el.dataset.m)));
    document.querySelector('[data-step="mass"][data-delta="-1"]').disabled=mass===0n;
    meta=mass===null?null:L.onset(mass);
    scene=null; t=0; ink=new Map(); view=null;
    const isHuge=!!meta && mass>512n;
    text("maxEntry",meta?pretty(meta.E):mass===null?"—":"无解");
    $("maxEntry").classList.toggle("long",!meta||String(meta.E).length>5);
    $("stepUnit").hidden=!meta;
    text("formula",meta?(meta.odd?"奇数":"偶数")+" · 12 × "+mass+(meta.odd?" − 97":" − 106"):
          mass===null?"请检查输入":"至少需要 11 个黑格");
    $("parity").hidden=!meta;
    $("oddRise").classList.toggle("current",!!meta && meta.odd);
    $("evenRise").classList.toggle("current",!!meta && !meta.odd);
    $("mass").title=mass===null?"":String(mass);
    curve(mass);
    if (meta && !isHuge) {
      scene=L.trace(mass);
      const x=scene.visits.map(v=>v[0]), y=scene.visits.map(v=>v[1]);
      scene.box=[Math.min(...x),Math.max(...x),Math.min(...y),Math.max(...y)];
      for (const [i,j] of scene.seed) ink.set(L.coord(i,j),[i,j]);
      $("time").max=scene.limit;
      text("timeEnd",scene.limit);
      const ratio=scene.E/scene.limit;
      $("marker").parentElement.style.setProperty("--marker","calc("+(ratio*100)+"% + "+(8-16*ratio)+"px)");
      text("entryPos",xy(...scene.visits[scene.E]));
    }
    $("empty").hidden=!!scene;
    $("board").hidden=!scene;
    $("hitTip").hidden=true;
    $("player").hidden=!scene;
    document.querySelector(".legend").hidden=!scene;
    all(".boardOptions button,.boardOptions input").forEach(el=>el.disabled=!scene);
    if (scene) {
      follow=false;
      motionMode(false);
      seek(0);
    } else {
      text("emptyMark",isHuge?"m > 512":mass===null?"m":"m < 11");
      text("emptyTitle",isHuge?"保留精确公式，不展开棋盘":mass===null?"请输入非负整数":"没有满足条件的初态");
      text("emptyBody",isHuge?"为保持逐步回放流畅，棋盘可展开到 512 个初始黑格。仍可查看精确入轨时间和压缩读数。":
        mass===null?"例如选择 11、12 或 17 个初始黑格。":"只有要求所有九位窗口都合法时，才有这个门槛。试试 11 个黑格，最晚在第 35 步入轨。");
      text("emptyAction",isHuge?"回到 17 个黑格":"试试 11 个黑格");
      $("emptyAction").onclick=()=>chooseMass(isHuge?17n:11n);
      text("stage",isHuge?"公式模式":"未运行");$("stage").className="badge";
      text("status","");$("bits").innerHTML="<span>·</span>".repeat(9);
      text("bitNote",isHuge?"当前仅显示公式与压缩读数。":"尚无可回放的读数。");
      ["position","heading","massNow"].forEach(id=>text(id,"—"));
      text("action",isHuge?"选择 11 至 512 个黑格可逐步回放。":"满足九位条件的最小初始黑格数为 11。");
    }
    text("recipe",meta?"本例的精确读数为 "+meta.prefix+" R^"+meta.copies+" C W^∞，最早永久入轨时刻 E = "+meta.E+"。":"当前没有对应的最晚入轨初态。");
    all('[data-record="entry"]').forEach(b=>{
      b.disabled=!meta;
      b.innerHTML=icon("copy")+(isHuge?"查看压缩读数":"查看初态与读数");
    });
  }
  function chooseMass(value) { $("mass").value=value.toString(); massChanged(); }
  function toggle(i) {
    const [x,y]=scene.visits[i], key=L.coord(x,y);
    if (!ink.delete(key)) ink.set(key,[x,y]);
  }
  function seek(k) {
    if (!scene) return;
    const target=Math.min(scene.limit,Math.max(0,Math.round(k)));
    while (t<target) toggle(t++);
    while (t>target) toggle(--t);
    const [x,y,h,b,count]=scene.visits[t];
    if (ink.size!==count || Number(ink.has(L.coord(x,y)))!==b) throw new Error("棋盘回放不一致");
    $("time").value=t;
    $("time").setAttribute("aria-valuetext","第 "+t+" 步");
    $("time").parentElement.style.setProperty("--progress",100*t/scene.limit+"%");
    $("hitTip").hidden=true;
    text("timeNow",t);
    $("prev").disabled=$("reset").disabled=t===0;
    $("next").disabled=t===scene.limit;
    $("jump").disabled=t===scene.E;
    const entered=t>=scene.E;
    text("stage",entered?"已入轨 · 相位 "+((t-scene.E)%104):"距入轨 "+(scene.E-t)+" 步");
    $("stage").className="badge"+(entered?" settled":"");
    const word=scene.bits.slice(t,t+9), match=L.phases.get(word);
    $("bits").innerHTML=[...word].map(b=>'<span class="'+(b==="1"?"one":"zero")+'">'+b+'</span>').join("");
    $("bits").setAttribute("aria-label",word);
    $("status").innerHTML=icon("tick")+"合法";
    text("bitNote","t = "+t+"，局部匹配 W 相位 "+match.join("、")+"。");
    text("position",xy(x,y)); text("heading",headings[h]); text("massNow",count+" 格");
    text("action","读"+(b?"黑 1，左转":"白 0，右转")+"　·　翻色后向"+headings[(h+5-2*b)%4]+"走一格");
    draw();
    if (t===scene.limit) pause();
  }
  function pause() {
    if (frame!==null) cancelAnimationFrame(frame);
    frame=null; play.innerHTML=icon("play")+"<span>播放</span>";
    play.setAttribute("aria-label","播放");
  }
  function animate(now) {
    if (!scene || frame===null) return;
    const seconds=Math.max(0,Math.min(now-tickStart,300))/1000;
    tickStart=now;
    ticks+=seconds*Number($("speed").value);
    const steps=Math.floor(ticks);
    ticks-=steps;
    if (steps>0) seek(t+steps);
    if (frame!==null) frame=requestAnimationFrame(animate);
  }
  function playback() {
    if (!scene || frame!==null) {pause();return;}
    if (t>=scene.limit) seek(0);
    play.innerHTML=icon("pause")+"<span>暂停</span>";
    play.setAttribute("aria-label","暂停");
    tickStart=performance.now();ticks=0;
    frame=requestAnimationFrame(animate);
  }
  function setTime(n) {pause(); seek(n);}
  $("mass").addEventListener("input",massChanged);
  all("[data-m]").forEach(el=>el.onclick=()=>chooseMass(BigInt(el.dataset.m)));
  $("fit").onclick=()=>motionMode(false);
  $("follow").onclick=()=>motionMode(true);
  $("path").onchange=()=>{$("trailKey").hidden=!$("path").checked;draw();};
  $("reset").onclick=()=>setTime(0);
  $("prev").onclick=()=>setTime(t-1);
  $("next").onclick=()=>setTime(t+1);
  $("jump").onclick=()=>{if(scene) setTime(scene.E);};
  $("time").oninput=e=>setTime(Number(e.target.value));
  play.onclick=playback;
  document.addEventListener("visibilitychange",()=>{if(document.hidden)pause();});
  document.addEventListener("keydown",e=>{
    if (!scene || tab!=="entry" || document.querySelector("dialog[open]") ||
        e.ctrlKey || e.metaKey || e.altKey || e.target.closest("input,select,textarea,button,summary")) return;
    if (e.key===" " || e.key==="ArrowLeft" || e.key==="ArrowRight") {
      e.preventDefault();
      if (e.key===" ") playback(); else setTime(t+(e.key==="ArrowLeft"?-1:1));
    }
  });


  function ant(cx,cy,angle,unit) {
    ctx.save();
    ctx.translate(cx,cy);
    ctx.rotate(Math.PI*angle/2);
    const scale=Math.min(46,Math.max(18,unit*1.22))/32;
    ctx.scale(scale,scale);
    ctx.lineWidth=2.1; ctx.lineCap="round"; ctx.lineJoin="round";
    const limbs=new Path2D("M-2 -10 L-5 -13 -7 -13 M2 -10 L5 -13 7 -13 M-2 -4 L-8 -7 -9 -10 M2 -4 L8 -7 9 -10 M-2 0 L-9 -1 -11 1 M2 0 L9 -1 11 1 M-2 3 L-7 6 -8 11 M2 3 L7 6 8 11");
    ctx.strokeStyle="#fff7ef";ctx.lineWidth=3.8;ctx.stroke(limbs);
    ctx.strokeStyle="#a72d0c";ctx.lineWidth=2;ctx.stroke(limbs);
    for (const [z,rx,ry,color] of [[8,4.7,5.6,"#e55125"],[-.6,3.2,3.5,"#e55125"],[-8,4.2,4.2,"#ed5e2e"]]) {
      ctx.beginPath();ctx.ellipse(0,z,rx,ry,0,0,2*Math.PI);
      ctx.strokeStyle="#fff5ee";ctx.lineWidth=2.4;ctx.stroke();
      ctx.fillStyle=color;ctx.fill();
    }
    ctx.beginPath();ctx.moveTo(-1.7,-8);ctx.lineTo(0,-10);ctx.lineTo(1.7,-8);
    ctx.strokeStyle="white";ctx.lineWidth=1.35;ctx.stroke();
    ctx.restore();
  }
  function draw() {
    if (tab!=="entry" || !scene || board.hidden) return;
    const w=board.clientWidth,h=board.clientHeight;
    if (!w || !h) return;
    const ratio=Math.max(1,Math.min(2,window.devicePixelRatio||1));
    if (board.width!==Math.round(w*ratio) || board.height!==Math.round(h*ratio)) {
      board.width=Math.round(w*ratio);board.height=Math.round(h*ratio);
    }
    ctx.setTransform(board.width/w,0,0,board.height/h,0,0);
    ctx.clearRect(0,0,w,h);
    const [l,r,d,u]=scene.box, [x,y,hg,b]=scene.visits[t],[ax,ay]=scene.visits[scene.E];
    const xpad=scene.m>=101n?37:28,ypad=23;
    const xa=xpad,xb=w-6,ya=6,yb=h-ypad;
    const k=follow?Math.min(40,(xb-xa)/10,(yb-ya)/8):
      Math.min(46,(xb-xa)/(r-l+2.6),(yb-ya)/(u-d+2.6),
               (xb-xa-26)/Math.max(1,r-l),(yb-ya-26)/Math.max(1,u-d));
    const xc=follow?x:(l+r)/2,yc=follow?y:(d+u)/2;
    const X=i=>(xa+xb)/2+(i-xc)*k,Y=j=>(ya+yb)/2-(j-yc)*k;
    const xlo=Math.floor(xc-(xb-xa)/2/k),xhi=Math.ceil(xc+(xb-xa)/2/k);
    const ylo=Math.floor(yc-(yb-ya)/2/k),yhi=Math.ceil(yc+(yb-ya)/2/k);
    view={k,xc,yc,xa,xb,ya,yb};
    board.setAttribute("aria-label","第 "+t+" 步，蚂蚁在 "+xy(x,y)+" 朝"+headings[hg]+
      "，读"+(b?"黑":"白")+"，现有 "+ink.size+" 个黑格。入轨点为 "+xy(ax,ay)+"。");
    ctx.save(); ctx.beginPath(); ctx.rect(xa,ya,xb-xa,yb-ya); ctx.clip();
    ctx.fillStyle="#fcfdfc";ctx.fillRect(xa,ya,xb-xa,yb-ya);
    if (k>=4.5) {
      ctx.beginPath();
      for (let i=xlo;i<=xhi;i++) {
        const a=Math.floor(X(i-.5))+.5;
        ctx.moveTo(a,ya);ctx.lineTo(a,yb);
      }
      for (let j=ylo;j<=yhi;j++) {
        const a=Math.floor(Y(j-.5))+.5;
        ctx.moveTo(xa,a);ctx.lineTo(xb,a);
      }
      ctx.strokeStyle=k>=13?"#dce6e2":"#e7eeeb";ctx.lineWidth=1;ctx.stroke();
    }
    const gap=k>=19 ? 1.45 : k>=9 ? .76 : 0;
    ctx.fillStyle="#173438";
    for (const [i,j] of ink.values()) {
      if (i<xlo || i>xhi || j<ylo || j>yhi) continue;
      const a=X(i)-k/2+gap,b=Y(j)-k/2+gap,side=k-2*gap;
      if (k>=14 && ctx.roundRect) {
        ctx.beginPath();ctx.roundRect(a,b,side,side,Math.min(4,k*.11));ctx.fill();
      } else ctx.fillRect(a,b,Math.max(side,1.05),Math.max(side,1.05));
    }
    if ($("path").checked && t<scene.limit) {
      const end=Math.min(t+104,scene.limit);
      ctx.beginPath();ctx.moveTo(X(x),Y(y));
      for (let i=t+1;i<=end;i++) {
        const p=scene.visits[i];ctx.lineTo(X(p[0]),Y(p[1]));
      }
      ctx.setLineDash(k>=16?[3.5,4]:[1.7,2.8]);ctx.lineJoin="round";
      ctx.strokeStyle="#84a8a4";ctx.lineWidth=k>=16?1.8:1.35;ctx.stroke();ctx.setLineDash([]);
    }
    const radius=Math.max(6,Math.min(16,k*.4));
    ctx.beginPath();ctx.arc(X(ax),Y(ay),radius,0,2*Math.PI);
    ctx.lineWidth=4.2;ctx.strokeStyle="#e5fff4";ctx.stroke();
    ctx.lineWidth=2.3;ctx.strokeStyle="#0a826d";ctx.stroke();
    ctx.beginPath();ctx.arc(X(ax),Y(ay),Math.min(3,radius/3),0,2*Math.PI);
    ctx.fillStyle="#0b9c7d";ctx.fill();
    ant(X(x),Y(y),hg,k);
    ctx.restore();
    ctx.font='11px "Cascadia Mono",Consolas,monospace';
    ctx.textAlign="center";ctx.textBaseline="middle";
    let sx=1,sy=1;
    while (sx*k<(Math.max(Math.abs(xlo),Math.abs(xhi))>99?31:24)) sx*=2;
    while (sy*k<17) sy*=2;
    for (let i=xlo;i<=xhi;i++) {
      if (i%sx || X(i)<xa+7 || X(i)>xb-9) continue;
      ctx.fillStyle=i?"#6a817f":"#106456";
      ctx.fillText(i,X(i),h-11);
    }
    ctx.textAlign="right";
    for (let j=ylo;j<=yhi;j++) {
      if (j%sy || Y(j)<ya+5 || Y(j)>yb-5) continue;
      ctx.fillStyle=j?"#6a817f":"#106456";
      ctx.fillText(j,xa-6,Y(j));
    }
    ctx.textAlign="center";ctx.fillStyle="#527675";ctx.font="italic 11px Georgia,serif";
    ctx.fillText("y",8,h-16);ctx.fillText("x",19,h-8);
  }
  function pointer(e) {
    if (!view || !scene || frame!==null) return;
    const tip=$("hitTip"),box=board.getBoundingClientRect();
    const a=e.clientX-box.left,b=e.clientY-box.top;
    const {xa,xb,ya,yb,k,xc,yc}=view;
    if (a<xa || a>=xb || b<ya || b>=yb) {tip.hidden=true;return;}
    const x=Math.round(xc+(a-(xa+xb)/2)/k), y=Math.round(yc+((ya+yb)/2-b)/k);
    tip.textContent=xy(x,y)+(ink.has(L.coord(x,y))?" · 黑":" · 白");
    tip.hidden=false;
    tip.style.left=Math.max(3,Math.min(xb-tip.offsetWidth,a+10))+"px";
    tip.style.top=(b<48?b+13:b-tip.offsetHeight-9)+"px";
  }
  board.addEventListener("pointermove",pointer);
  board.addEventListener("pointerdown",pointer);
  board.addEventListener("pointerleave",e=>{if (e.pointerType!=="touch") $("hitTip").hidden=true;});
  document.addEventListener("pointerdown",e=>{if (e.target!==board) $("hitTip").hidden=true;});
  if (window.ResizeObserver) new ResizeObserver(()=>{$("hitTip").hidden=true;draw();}).observe($("plot"));
  window.addEventListener("resize",draw);


  const labels={
    "all feasible placements":"全部可行摆放",
    "exact cost":"用尽预算",
    "one optimizer":"展示一例",
    "unique X":"唯一解 X",
    "X and at least one other":"X 与其他解并列",
    "Y ray":"无穷多解 Y",
    "X and Y ray":"X 与无穷多个 Y"
  };
  const isX=(v,B)=>B>=225n && v.mask==="0x453A" && v.x===425n-2n*B && v.y===454n-2n*B;
  const hasY=v=>!!v.all_Y_indices_from_minimum;
  const tie=v=>v.also_X || v.example_tie;
  function mini(v) {
    const mask=Number.parseInt(v.mask,16);
    const isx=isX(v,v.budget),isy=hasY(v);
    const fill=isy?"#bf4e27":isx?"#0e7364":"#203a41";
    let s='<svg viewBox="0 0 31 31" aria-hidden="true">';
    for (let i=0;i<16;i++) {
      s+='<rect x="'+(i%4)*8+'" y="'+(3-(i>>2))*8+'" width="6.5" height="6.5" rx="1.1" fill="'+
        ((mask>>i)&1?fill:"#dbe5e0")+'" stroke="none"/>';
    }
    return s+"</svg>"+(v.also_X?"X、Y":v.example_tie?"X 等":isx?"X":isy?"Y":v.mask.slice(2));
  }
  function setCell(i) {
    selectedCell=i;
    for (const b of all("[data-cell]")) {
      b.classList.toggle("selected",Number(b.dataset.cell)===i);
    }
    if (!placement || i<0) {text("cellInfo","点格子可查看绝对坐标");return;}
    const a=placement.x+BigInt(i%4),b=placement.y+BigInt(i>>2);
    const bit=Number.parseInt(placement.mask,16)>>i&1;
    text("cellInfo",xy(a,b)+" · "+(bit?"黑格":"白格"));
  }
  function stamp(v) {
    const mask=Number.parseInt(v.mask,16);
    let html="";
    for (let j=3;j>=0;j--) {
      html+="<span>"+j+"</span>";
      for (let i=0;i<4;i++) {
        const pos=i+4*j,b=(mask>>pos)&1;
        const note="局部 "+xy(i,j)+"，绝对 "+xy(v.x+BigInt(i),v.y+BigInt(j))+"，"+(b?"黑格":"白格");
        html+='<button type="button" data-cell="'+pos+'" class="'+(b?"dark":"")+'" aria-label="'+note+'"></button>';
      }
    }
    html+="<span>y/x</span><span>0</span><span>1</span><span>2</span><span>3</span>";
    $("stamp").innerHTML=html;
    for (const el of all("[data-cell]")) {
      el.onclick=el.onfocus=()=>setCell(Number(el.dataset.cell));
    }
    setCell(selectedCell);
  }
  function showPlacement() {
    if (!q) return;
    if (choice===1 && !tie(q)) choice=0;
    placement=choice===1?tie(q):hasY(q)?L.yMember(q,nY):q;
    const v=placement, isx=isX(v,q.budget), isy=hasY(v);
    let name=isx?"X · 预算 "+pretty(q.budget):isy?"Y · 下标 "+pretty(nY):"最优摆放示例";
    let note="表中保留一个达到极值的摆放，不能据此断定它是唯一解。";
    switch (q.case) {
      case "all feasible placements":
        note="所有长度不超过 4 的二进制词都能在标准周期中找到。每种可行摆放都达到 0。";break;
      case "exact cost":
        note="目标本身就是五位缺陷数。只要 N₅ = B 就达到极值，这里显示一种摆放。";break;
      case "unique X":
        note="只有这组黑格坐标达到极值。图中的 4 × 4 方框是局部坐标，蚂蚁始终从绝对原点出发。";break;
      case "X and at least one other":
        note="X 和另一个摆放达到相同极值。可切换查看两组坐标，这里不排除还有其他最优解。";break;
      case "Y ray":
      case "X and Y ray":
        note=isy?"每个 n ≥ "+q.minimum_Y_index+" 的 Y 都最优。下标加 1，全部黑格向左、向下各移 2 格，极值不变。":
          "X 也达到极值，且用尽预算。与它并列的有全部 n ≥ "+q.minimum_Y_index+" 的 Y。";
        if (q.also_X && isy) note+="另有一个并列解 X。";
        break;
    }
    if (v.N5<q.budget && q.r>4n)
      note+=" 这个摆放比预算少用 "+pretty(q.budget-v.N5)+" 个五位缺陷。";
    text("placementName",name);text("placementReason",note);
    text("mask",v.mask);text("blackCount",L.points(v).length+" 格");
    text("used",pretty(v.N5));text("anchor",xy(v.x,v.y));
    $("rayEditor").hidden=!isy;
    if (isy) {
      text("minN",q.minimum_Y_index);
      $("rayN").title=String(nY);
      document.querySelector('[data-step="rayN"][data-delta="-1"]').disabled=nY===q.minimum_Y_index;
      $("minRay").disabled=nY===q.minimum_Y_index && !$("rayError").textContent;
    }
    stamp(v);
    all("[data-choice]").forEach(el=>pressed(el,Number(el.dataset.choice)===choice));
  }
  function rayChanged() {
    if (!q || !hasY(q)) return;
    let error="";
    try {nY=L.parseInteger($("rayN").value,q.minimum_Y_index);}
    catch (e) {error=e.message+"。仍显示 n = "+nY+"。";}
    $("rayN").setAttribute("aria-invalid",String(!!error));
    showFieldError("rayError",error);
    $("minRay").disabled=!error && nY===q.minimum_Y_index;
    all('[data-record="budget"]').forEach(b=>b.disabled=!!error);
    if (!error) showPlacement();
  }
  function setWinner(i) {
    choice=i;selectedCell=-1;
    $("rayN").value=nY.toString();
    showFieldError("rayError","");
    $("rayN").setAttribute("aria-invalid","false");
    all('[data-record="budget"]').forEach(b=>b.disabled=false);
    showPlacement();
  }
  function comparison() {
    const B=q.budget,r=q.r;
    let start=B>0n?B-1n:0n;
    let note="各行分别求最优解。表中图形只展示一个代表，颜色区分 X、Y 和其他摆放。";
    if (r===10n && B>=280n && B<=282n) {
      start=280n;note="预算 280 时，一个只用 279 的摆放就能取得 7,701。加到 281 后，X 唯一最优，极值增加 43。";
    } else if (r===55981n && B>=3822n && B<=3824n) {
      start=3822n;note="预算从 3,822 增至 3,824，最优解经历 X → Y → X。中间一行，Y 比 X 恰好多出 4 个坏窗口。";
    } else if (r===56073n && B>=3826n && B<=3828n) {
      start=3826n;note="预算 3,827 时，X 与所有 n ≥ 522 的 Y 并列。再增加一个单位预算，X 成为唯一解。";
    } else if (r>999999999n || B>99999999n) {
      note="此处超长数字用省略号缩写。点选一行即可查看精确值，导出的记录保留全部数字。";
    } else if (q.r<=4n) {
      note="每种可行摆放都最优，图形只显示一例。";
    } else if (q.r===5n) {
      note="窗口长度刚好为 5 时，极值等于预算，每一档都可用尽。";
    }
    let html='<div class="resultRow header"><span>预算 B</span><span>图形</span><span>最大缺陷数</span></div>';
    for (let i=0n;i<3n;i++) {
      const b=start+i,v=L.query(b,r);
      const desc="预算 "+b+"，最大值 "+v.value+"，"+labels[v.case];
      html+='<button type="button" class="resultRow" data-budget="'+b+'" aria-pressed="'+(b===B)+
        '" title="'+desc+'" aria-label="'+desc+'"><span>'+compact(b)+'</span><span class="mini">'+
        mini(v)+'</span><span>'+compact(v.value)+'</span></button>';
    }
    $("comparison").innerHTML=html;
    text("comparisonNote",note);
    all("[data-budget]").forEach(el=>el.onclick=()=>{
      const v=el.dataset.budget;
      $("B").value=v;calculate();
      const active=document.querySelector('[data-budget="'+v+'"]');
      if (active) active.focus({preventScroll:true});
      if (window.innerWidth<=930) $("winnerTitle").scrollIntoView({block:"start"});
    });
  }
  function showThreshold(r) {
    if (lastThreshold===r) return;
    lastThreshold=r;
    $("thresholdBoxes").hidden=r<6n;
    if (r<6n) {
      text("thresholdNote","从 r = 6 起比较 X 的持续最优门槛。当前长度有直接公式，无需比较门槛。");
      return;
    }
    const a=L.threshold(r,false),u=L.threshold(r,true);
    for (const [id,n] of [["thValue",a],["thUnique",u]]) {
      text(id,"B ≥ "+pretty(n));$(id).classList.toggle("long",n>99999n);
    }
    text("thresholdNote","X 指掩码 0x453A 的指定平移。固定当前长度，从相应预算起，X 在往后每一档都满足该条件。门槛前也可能获胜。");
  }
  function calculate() {
    let B=null,r=null;const issues=[];
    try {B=L.parseInteger($("B").value);} catch(e) {issues.push("预算 B 错误，"+e.message);}
    try {r=L.parseInteger($("r").value,1n);} catch(e) {issues.push("窗口长度 r 错误，"+e.message);}
    $("B").setAttribute("aria-invalid",String(B===null));$("r").setAttribute("aria-invalid",String(r===null));
    document.querySelector('[data-step="B"][data-delta="-1"]').disabled=B===0n;
    document.querySelector('[data-step="r"][data-delta="-1"]').disabled=r===1n;
    all("[data-b][data-r]").forEach(el=>pressed(el,B===BigInt(el.dataset.b) && r===BigInt(el.dataset.r)));
    showFieldError("qError",issues.join("。"));
    $("queryResults").hidden=!!issues.length;
    q=placement=null;
    if (issues.length) return;
    q=L.query(B,r);
    nY=q.minimum_Y_index??0n;
    $("B").title=String(B);$("r").title=String(r);
    $("question").innerHTML="最大缺陷数 <i>M</i><sub>r</sub>(<i>B</i>) <span>r = "+pretty(r)+"，B = "+pretty(B)+"</span>";
    text("answer",pretty(q.value));
    $("answer").classList.toggle("long",String(q.value).length>8);
    text("winnerStatus",labels[q.case]);
    const list=$("switchWinner");
    list.hidden=!tie(q);list.innerHTML="";
    if (tie(q)) {
      const names=q.also_X?["Y 系列","X"]:["X","另一个解"];
      names.forEach((name,i)=>{
        const b=document.createElement("button");
        b.type="button";b.dataset.choice=i;b.textContent=name;
        b.onclick=()=>setWinner(i);list.appendChild(b);
      });
    }
    setWinner(0);comparison();showThreshold(r);
  }
  $("toRows").onclick=()=>{
    const row=document.querySelector('[data-budget][aria-pressed="true"]');
    $("compareTitle").scrollIntoView({block:"start"});
    if (row) row.focus({preventScroll:true});
  };
  $("queryForm").addEventListener("submit",e=>{e.preventDefault();calculate();});
  for (const id of ["B","r"]) $(id).addEventListener("input",calculate);
  all("[data-b][data-r]").forEach(el=>el.onclick=()=>{
    $("B").value=el.dataset.b;$("r").value=el.dataset.r;calculate();
  });
  $("rayN").addEventListener("input",rayChanged);
  $("minRay").onclick=()=>{$("rayN").value=q.minimum_Y_index.toString();rayChanged();};
  all("[data-step]").forEach(el=>el.onclick=()=>{
    const id=el.dataset.step,field=$(id),delta=BigInt(el.dataset.delta);
    const lo=id==="r"?1n:id==="rayN"?q.minimum_Y_index:0n;
    let n;
    try {n=L.parseInteger(field.value,lo)+delta;}
    catch(e) {n=lo;}
    field.value=(n<lo?lo:n).toString();
    field.dispatchEvent(new Event("input"));
  });


  const wordDefinitions="R = "+L.R+"\nC = "+L.C+"\nW = "+L.W;
  text("blocks",wordDefinitions);
  text("wordGuide","W = "+L.W);
  function entryText() {
    const lines=[
      "兰顿蚂蚁 · 九位合法条件下最晚入轨 · AI 研究稿",
      "起点 (0, 0) 朝北，x 向东，y 向北，白 0 黑 1。",
      "m = "+mass, "E_max = "+meta.E,
      "完整读数 = "+(meta.prefix?meta.prefix+" ":"")+"R^"+meta.copies+" C W^∞",wordDefinitions
    ];
    if (scene) {
      const [x,y,h,b,k]=scene.visits[t];
      lines.push("","入轨点 = "+xy(...scene.visits[scene.E]),
        "t = "+t+"，更新前位置 "+xy(x,y)+"，朝"+headings[h]+"，读 "+b+"，黑格数 "+k,
        "当前九位窗口 = "+scene.bits.slice(t,t+9),
        "","初始黑格 (x, y)，每行一个，其他格点均为白色",
        ...scene.seed.map(([x,y])=>xy(x,y)),
        "","入轨前的 "+scene.E+" 位读数",scene.bits.slice(0,scene.E));
    } else {
      lines.push("","压缩表示。按完整读数的前缀和第一个 W 遍历路径，首次访问时读 1 的格点组成初始黑格集。");
    }
    return lines.join("\n")+"\n";
  }
  function budgetText() {
    const pts=L.points(placement);
    const lines=[
      "兰顿蚂蚁 · 4 × 4 框内的平移极值 · AI 研究稿",
      "起点 (0, 0) 朝北，x 向东，y 向北。掩码位 i+4j 表示局部格 (i,j)。",
      "B = "+q.budget,"r = "+q.r,"M_r(B) = "+q.value,
      "最优解情况 = "+labels[q.case],"当前摆放的 N5 = "+placement.N5,
      "图形掩码 = "+placement.mask,"4 × 4 左下角 = "+xy(placement.x,placement.y)
    ];
    if (hasY(q)) {
      lines.push("最优 Y 下标范围 n ≥ "+q.minimum_Y_index);
      if (hasY(placement)) lines.push("当前 Y 下标 n = "+nY);
    }
    if (q.r>=6n) lines.push("X 持续最优的最小预算 = "+L.threshold(q.r,false),
      "X 持续唯一最优的最小预算 = "+L.threshold(q.r,true));
    lines.push("","初始黑格 "+pts.length+" 个，绝对坐标 (x, y)，其他格点均为白色",
               ...pts.map(([x,y])=>xy(x,y)));
    return lines.join("\n")+"\n";
  }
  function showDialog(id) {
    pause();
    const el=$(id);
    el.showModal();el.scrollTop=0;
  }
  all("[data-open]").forEach(b=>b.onclick=()=>showDialog(b.dataset.open));
  all("[data-record]").forEach(b=>b.onclick=()=>{
    const entry=b.dataset.record==="entry";
    const input=$("recordText");
    text("recordTitle",entry?"初态与完整读数":"最优摆放记录");
    text("recordHint",entry?(scene?"记录包含初始黑格、当前时刻和入轨前缀。":"仅保存压缩读数，不展开大规模坐标。"):
         "记录保留当前选中的一组绝对坐标，大整数逐位保存。");
    text("copyStatus","");
    input.value=entry?entryText():budgetText();
    input.dataset.filename=entry?"langton-entry.txt":"langton-budget.txt";
    showDialog("record");input.scrollTop=0;
  });
  all("[data-close]").forEach(b=>b.onclick=()=>b.closest("dialog").close());
  all("dialog").forEach(el=>el.onclick=e=>{
    if (e.target!==el) return;
    const r=el.getBoundingClientRect();
    if (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) el.close();
  });
  $("copyRecord").onclick=async()=>{
    const input=$("recordText");
    let copied=false;
    try {await navigator.clipboard.writeText(input.value);copied=true;}
    catch(e) {
      input.focus();input.select();
      try {copied=document.execCommand("copy");} catch(e) {copied=false;}
    }
    text("copyStatus",copied?"已复制":"已选中，请手动复制");
  };
  $("saveRecord").onclick=()=>{
    const input=$("recordText");
    const url=URL.createObjectURL(new Blob(["\ufeff",input.value],{type:"text/plain;charset=utf-8"}));
    const link=document.createElement("a");
    link.href=url;link.download=input.dataset.filename;document.body.appendChild(link);
    link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),10000);
  };
  massChanged();
  activeTab("entry");
})();
