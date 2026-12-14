/* Optional local regression. Run with Playwright + Chromium installed.
   Use BROWSER_EXE to supply a custom path, and --shots for screenshots. */
"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path");
const {pathToFileURL}=require("node:url");
const {chromium}=require("playwright");
const exe=process.env.BROWSER_EXE || [
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/usr/bin/chromium","/usr/bin/google-chrome",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
].find(fs.existsSync);
const url=pathToFileURL(path.join(__dirname,"langton-thresholds.html")).href;
const shots=process.argv.includes("--shots"), dest=process.env.SHOT_DIR || path.join(__dirname,".qa");
if(shots) fs.mkdirSync(dest,{recursive:true});
const errors=[]; let checks=0;
const widths=[320,350,360,375,385,390,412,480,540,560,561,660,735,736,760,800,880,881,920,1024,1090,1091,1260,1440];
async function settle(page) {
  await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
}
async function shot(page,name) {
  if (shots) {
    await settle(page);
    await page.screenshot({path:path.join(dest,name+".png"),fullPage:true});
  }
}
async function layout(page,where) {
  await settle(page);
  const bad=await page.evaluate(()=>{
    const result=[];
    if(document.body.scrollWidth>innerWidth+1) result.push("body "+document.body.scrollWidth+">"+innerWidth);
    for (const el of document.querySelectorAll("section,article,aside,.field,.leftboard,.notes,.summary,.legend,.info-line,.budget-keys,.toggle,.jumps,button,p,dd,td,h2,strong,.readout,.limits,.dialog-body")) {
      if(el.clientWidth<1) continue;
      const r=el.getBoundingClientRect();
      if(r.left< -2 || r.right>innerWidth+2 || el.scrollWidth>el.clientWidth+2) {
        result.push([el.tagName,el.id||el.className,Math.round(r.left),Math.round(r.right),el.clientWidth,el.scrollWidth]);
      }
    }
    for(const id of ["board","chart"]) {
      const r=document.getElementById(id).getBoundingClientRect();
      if(r.width<208 || r.height<150) result.push(["tiny",id,r.width,r.height]);
    }
    if(!document.getElementById("fatal").hidden) result.push("page error");
    const label=[...document.querySelectorAll("#chart text")].filter(el=>el.getAttribute("text-anchor")==="middle");
    const order=label.map(el=>el.getBoundingClientRect()).sort((a,b)=>a.x-b.x);
    for(let i=1;i<order.length;i++) if(order[i-1].right>order[i].left+1) result.push("x-axis collision");
    return result;
  });
  checks++;
  if (bad.length) errors.push([where,page.viewportSize().width,bad]);
}
async function open(browser,width,mobile) {
  const context=await browser.newContext({viewport:{width,height:900},offline:true,
    locale:"zh-CN",isMobile:mobile,hasTouch:mobile,deviceScaleFactor:mobile ? 2 : 1,
    reducedMotion:"reduce",acceptDownloads:true});
  context.on("request",r=>{if(/^(https?|wss?):/.test(r.url())) errors.push(r.url());});
  const page=await context.newPage();
  page.on("pageerror",e=>errors.push(e.stack));
  page.on("websocket",ws=>errors.push("unexpected socket "+ws.url()));
  page.on("console",e=>{if(e.type()==="error")errors.push(e.text().slice(0,200));});
  page.on("request",r=>{ if(r.url()!==url && !r.url().startsWith("blob:")) errors.push(r.url()); });
  await page.addInitScript(()=>{
    Object.defineProperty(navigator,"clipboard",{configurable:true,value:{
      writeText:async value=>{window.copied=value;}
    }});
  });
  await page.goto(url);
  await settle(page);
  return page;
}
async function mainTest(page) {
  const l=s=>page.locator(s);
  const click=s=>l(s).click();
  const value=s=>l(s).textContent();
  const fill=async(s,v)=>l(s).fill(String(v));
  const expect=async(s,v)=>assert.equal(await value(s),String(v),s);
  const check=async (s,rx)=>assert.match(await value(s),rx,s);
  const setRange=async (id,n)=>l(id).evaluate((el,v)=>{
    el.value=v;el.dispatchEvent(new Event("input"));
  },n);
  await layout(page,"open");
  await expect("#status","入轨时间无上限");await expect("#low",0);await expect("#high",0);
  await expect("#entry","3,406");await expect("#split","第 3,413 步");
  await expect("#step","3,413");await expect("#actual",0);
  const paint=await l("#board").evaluate(el=>{
    const bytes=el.getContext("2d").getImageData(0,0,el.width,el.height).data;
    const counts=[0,0,0];
    for(let i=0;i<bytes.length;i+=4) {
      if(bytes[i]===32&&bytes[i+1]===68)counts[0]++;
      if(bytes[i]===218&&bytes[i+1]===108)counts[1]++;
      if(bytes[i]===190&&bytes[i+1]===50)counts[2]++;
    }
    return counts;
  });
  assert.ok(paint[0]>3000&&paint[1]>800&&paint[2]>8,paint.join(","));
  await shot(page,"desktop");
  await click("#advanceCycle");await expect("#entry","3,510");await expect("#step","3,517");
  await setRange("#nr",64);await expect("#entry","10,062");
  await fill("#nval","-3");assert.ok(await l("#nError").isVisible());
  await page.keyboard.press("Escape");assert.ok(!await l("#nError").isVisible());
  await fill("#nval","10000000000000000000000000");
  assert.ok(await l("#static").isVisible());
  assert.equal(await l("#entry").getAttribute("title"),String(3406n+104n*10n**25n));
  await click("#advanceCycle");assert.equal(await l("#nval").inputValue(),String(10n**25n+1n));
  await fill("#nval",64);await expect("#entry","10,062");
  await click("#initial");await expect("#step",0);await check("#place",/0, 0.+朝北.+16 黑格/);
  await click("#next");await expect("#step",1);await check("#place",/1, 0.+朝东/);
  await click("#prev");await expect("#step",0);
  await click("#atEntry");await expect("#flag","入轨点");
  await click("#atSplit");await expect("#step","10,069");
  await click("#play");await page.waitForFunction(()=>document.getElementById("step").textContent!=="10,069");
  await click("#play");await click("#fit");await click("#follow");await l("#board").hover();
  assert.ok(await l("#hover").isVisible());
  await click("#baseMode");await expect("#entry",0);await expect("#sites","11 格");
  await click('[data-case="15,8,0"]');
  await expect("#status","入轨时间有上限");await check("#reason",/7,318.+282/);
  await expect("#entry",282);await expect("#sites","15 格");await expect("#high",1);
  await click("#atEntry");await expect("#step",282);await expect("#flag","入轨点");
  await click("#delayMode");await expect("#complies","超过当前预算");
  await click("#latestMode");await expect("#entry",282);
  await click("#setD");await expect("#status","入轨时间无上限");
  await click('[data-case="16,9,0"]');await expect("#entry",86);
  await expect("#high",4);await expect("#sites","16 格");
  await click('[data-case="22,9,1"]');await expect("#high",1);await expect("#actual",1);
  await click("#fault");await expect("#flag","缺陷 1/1");
  assert.ok(await l("#fault").isDisabled());
  await click('[data-case="10,9,1"]');await expect("#status","没有可行初态");
  await expect("#low",2);await expect("#complies","超过当前预算");
  await click("#fault");await expect("#flag","缺陷 1/2");
  await click("#fault");await expect("#flag","缺陷 2/2");
  await click("#setB");await expect("#status","入轨时间有上限");
  await fill("#k","１３");await fill("#m","１２");await click("#zero");
  await expect("#entry",0);await check("#reason",/第 0 步/);
  await fill("#k","0");assert.ok(await l("#error").isVisible());
  await page.keyboard.press("Escape");assert.ok(!await l("#error").isVisible());
  await fill("#B","1,2");assert.ok(await l("#error").isVisible());
  await fill("#B","12,300");assert.ok(!await l("#error").isVisible());
  await fill("#m","0");await expect("#high","∞");await expect("#entry","9,977");
  assert.ok(await l("#delayMode").isDisabled());
  await setRange("#kr",9);await expect("#low","3,794");
  await setRange("#mr",16);await expect("#high",4);
  await click("#readChart");await click('[data-pick="11"]');assert.equal(await l("#m").inputValue(),"11");
  await click("#help");await check("#stdWord",/^1011000011[01]{94}$/);await page.keyboard.press("Escape");
  await l("#chart").hover();assert.ok(await l("#tooltip").isVisible());
  await l("#chart").click({position:{x:45,y:60}});assert.equal(await l("#m").inputValue(),"0");
  await fill("#m",16);await fill("#k","1000000000000000000000000");await click("#setD");
  assert.ok(await l("#static").isVisible());await layout(page,"symbolic");
  await shot(page,"symbolic");
  await click("#record");const raw=await l("#raw").inputValue();assert.ok(raw.includes("1000000000000000000000000"));
  await click("#copy");assert.equal(await page.evaluate(()=>window.copied),raw);
  const [download]=await Promise.all([page.waitForEvent("download"),click("#save")]);
  const saved=fs.readFileSync(await download.path(),"utf-8").replace(/^\uFEFF/,"");
  assert.equal(saved,raw);
  await download.delete();await click("#close");
  await click('[data-case="16,8,0"]');
}
async function varied(page) {
  const toggle=async str=>page.locator('[data-case="'+str+'"]').click();
  for(const width of widths) {
    await page.setViewportSize({width,height:875});
    await toggle("16,8,0");await layout(page,"delay");
    await toggle("15,8,0");await layout(page,"latest");
    if([320,390,561,735,736,880,881,1091,1440].includes(width)) {
      await page.locator("#explain summary").click();
      await layout(page,"open formula");
      await page.locator("#explain summary").click();
      await page.locator("#record").click();await layout(page,"record");await page.keyboard.press("Escape");
      await page.locator("#k").fill("1000000000000000000000000000000");
      await page.locator("#m").fill("200000000000000000000");
      await page.locator("#setD").click();await layout(page,"big");
      await page.locator("#readChart").click();await layout(page,"big table");await page.keyboard.press("Escape");
    }
  }
}
(async()=>{
  const browser=await chromium.launch({executablePath:exe,headless:true});
  try {
    const desk=await open(browser,1380,false);
    await mainTest(desk);
    await varied(desk);
    await desk.context().close();
    const mobile=await open(browser,385,true);
    await layout(mobile,"mobile");await shot(mobile,"mobile");
    await mobile.locator('[data-case="15,8,0"]').tap();
    assert.equal(await mobile.locator("#entry").textContent(),"282");
    await mobile.locator("#atEntry").tap();assert.equal(await mobile.locator("#step").textContent(),"282");
    await layout(mobile,"mobile maximum");await shot(mobile,"mobile-max");
    await mobile.locator("#delayMode").tap();await mobile.locator("#setD").tap();
    await mobile.locator("#initial").tap();await mobile.locator("#next").tap();
    assert.equal(await mobile.locator("#step").textContent(),"1");
    await mobile.context().close();
  } finally {
    await browser.close();
  }
  if(errors.length) {
    console.error("Errors:",errors.length,JSON.stringify(errors.slice(0,10)));
    throw Error("Browser regression failed");
  }
  console.log("Chromium",browser.version(),"offline file test");
  console.log("Viewport widths",widths.join(", "),"plus touch at 385 CSS px / DPR 2");
  console.log("Layout checks",checks,"with no chart clipping or horizontal page overflow.");
  console.log("PASS. Examples, exact census, finite and delayed replays, step controls, canvas colours,");
  console.log("defect selection, large period inputs, copy and TXT export. No network requests.");
})().catch(e=>{console.error(e);process.exitCode=1;});
