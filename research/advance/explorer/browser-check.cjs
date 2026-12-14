/* Optional local browser regression. Playwright plus a Chromium-family browser.
   Usage: node browser-check.cjs [--shots]. Set BROWSER_EXE for a custom path. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const url = pathToFileURL(path.join(__dirname,"langton-lab.html")).href;
const capture = process.argv.includes("--shots");
const qa = path.join(__dirname,".qa");
if (capture) fs.mkdirSync(qa,{recursive:true});
const exe = process.env.BROWSER_EXE || [
  path.join(process.env["ProgramFiles(x86)"] || "C:/Program Files (x86)", "Microsoft/Edge/Application/msedge.exe"),
  path.join(process.env.ProgramFiles || "C:/Program Files", "Google/Chrome/Application/chrome.exe"),
  "/usr/bin/chromium","/usr/bin/google-chrome",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
].find(s=>fs.existsSync(s));
const issues = [];
let inspected=0;
const same=(got,expected,message)=>assert.equal(got,expected,message);
const shot=async(page,slug)=>{
  if (capture) await page.screenshot({path:path.join(qa,slug+".png"),fullPage:true});
};
async function pageFrom(browser,width,height,mobile=false) {
  const context = await browser.newContext({
    viewport:{width,height}, offline:true, acceptDownloads:true, locale:"zh-CN",
    deviceScaleFactor:mobile?2:1,isMobile:mobile,hasTouch:mobile,
  });
  // Edge's own download pane loads edge:// resources in a different view.
  // Detect network access across the entire context and non-local resources on the lab page.
  context.on("request",req=>{if (/^(?:https?|wss?|ftp):/i.test(req.url())) issues.push("network "+req.url());});
  const page = await context.newPage();
  page.on("request",req=>{if (req.url()!==url && !req.url().startsWith("blob:")) issues.push("unexpected "+req.url());});
  page.on("websocket",socket=>issues.push("socket "+socket.url()));
  page.on("pageerror",e=>issues.push(e.stack));
  page.on("console",m=>{if(m.type()==="error") issues.push(m.text().slice(0,180));});
  // Exercise the copy gesture without touching the system clipboard.
  await page.addInitScript(()=>{
    Object.defineProperty(navigator,"clipboard",{
      value:{writeText:async value=>{window.lastCopy=value;}},configurable:true
    });
  });
  page.setDefaultTimeout(6500);
  await page.goto(url);
  await page.waitForFunction(()=>document.getElementById("status").textContent.length>0);
  return page;
}
async function layout(page,label) {
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const problems=await page.evaluate(()=>{
    const bad=[];
    if(document.documentElement.scrollWidth>document.documentElement.clientWidth+1) bad.push("body");
    for (const e of document.querySelectorAll(".panel,.boardTop,.transport,.settings,.resultDark,"+
         ".answerHead,.answerNumber,.paramRow,.pairList,.stamp,.queryFields,.intro,.bar,.timeline,"+
         ".overline,#comparison,#thresholdBoxes,.codebox,.rayLabel,dialog,.empty,.resultRow,.legend")) {
      if (e.clientWidth && e.scrollWidth>e.clientWidth+2)
        bad.push([e.id||e.className,e.scrollWidth,e.clientWidth]);
    }
    for(const e of document.querySelectorAll(".empty:not([hidden])")) {
      if(e.clientHeight && e.scrollHeight>e.clientHeight+2) bad.push(["empty clipping",e.scrollHeight,e.clientHeight]);
    }
    return bad;
  });
  assert.deepEqual(problems,[],label+" "+JSON.stringify(problems));
  inspected++;
}
async function testDesktop(page) {
  const loc=s=>page.locator(s);
  const click=s=>loc(s).click();
  const value=s=>loc(s).inputValue();
  const txt=s=>loc(s).textContent();
  const visible=s=>loc(s).isVisible();
  const fill=(s,v)=>loc(s).fill(String(v));
  const eqText=async(s,v)=>same(await txt(s),String(v),s);
  const w=await page.evaluate(()=>JSON.parse(document.getElementById("lab-data").textContent).W);
  const setTime=async n=>page.evaluate(k=>{
    const s=document.getElementById("time");s.value=String(k);s.dispatchEvent(new Event("input"));
  },n);
  await layout(page,"initial");
  await shot(page,"desktop-entry");
  await eqText("#maxEntry","107");await eqText("#massNow","17 格");
  await eqText("#position","(0, 0)");await eqText("#heading","北");
  await eqText("#entryPos","(8, -1)");
  await click("#path");
  const paint=await loc("#board").evaluate(c=>{
    const a=c.getContext("2d").getImageData(0,0,c.width,c.height).data;
    let tile=0,ant=0;
    for (let i=0;i<a.length;i+=4) {
      if (a[i]===23 && a[i+1]===52 && a[i+2]===56) tile++;
      if (a[i]>185 && a[i+1]<125 && a[i+2]<85) ant++;
    }
    return [tile,ant];
  });
  assert.ok(paint[0]>3000 && paint[1]>20,"painted cells and ant "+paint);
  await loc("#board").hover();assert.ok(await visible("#hitTip"));
  await click("#path");await click("#follow");
  same(await loc("#follow").getAttribute("aria-pressed"),"true");
  await click("#fit");
  await click("#next");await eqText("#position","(1, 0)");await eqText("#heading","东");
  await eqText("#massNow","18 格");await click("#prev");await eqText("#massNow","17 格");

  for(const [m,e,x,y] of [[11,35,2,-1],[12,38,1,3],[17,107,8,-1],[18,110,1,9]]) {
    await click('[data-m="'+m+'"]');
    await eqText("#maxEntry",e);await eqText("#timeNow",0);await eqText("#timeEnd",e+208);
    await eqText("#massNow",m+" 格");
    await click("#jump");await eqText("#timeNow",e);await eqText("#position","("+x+", "+y+")");
    await eqText("#stage","已入轨 · 相位 0");await eqText("#bits",w.slice(0,9));
    await click("#prev");assert.notEqual((await txt("#bits"))[0],w.at(-1));
    await eqText("#stage","距入轨 1 步");
    await setTime(e+104);await eqText("#bits",w.slice(0,9));
    await setTime(e+208);await eqText("#bits",w.slice(0,9));
    assert.ok(await loc("#next").isDisabled());
    await click("#reset");await eqText("#massNow",m+" 格");
  }
  await click('[data-m="10"]');await eqText("#maxEntry","无解");
  assert.ok(!(await visible("#player")));await click("#emptyAction");await eqText("#maxEntry",35);
  await click('[data-step="mass"][data-delta="1"]');await eqText("#maxEntry",38);
  await fill("#mass","-2");assert.ok(await visible("#massError"));
  await fill("#mass",512);await eqText("#maxEntry","6,038");
  await setTime(6246);await eqText("#bits",w.slice(0,9));
  await fill("#mass","1000000000000000000000000");
  await eqText("#maxEntry",(12n*10n**24n-106n).toLocaleString("en-US"));
  assert.ok(await visible("#empty"));await click("#emptyAction");await eqText("#maxEntry",107);
  await loc("#speed").selectOption("32");await click("#play");
  await page.waitForFunction(()=>Number(document.getElementById("timeNow").textContent)>1);
  await click("#play");
  const stopped=await value("#time");
  await page.waitForTimeout(100);same(await value("#time"),stopped);
  await click("#jump");await shot(page,"desktop-settled");
  await click("#entryNotes summary");await click('[data-record="entry"]');
  let record=await value("#recordText");
  assert.match(record,/E_max = 107/);assert.match(record,/t = 107/);
  same(record.split("\n").filter(s=>/^\(-?\d+, -?\d+\)$/.test(s)).length,17);
  await click("#copyRecord");
  await page.waitForFunction(()=>!!window.lastCopy);
  same(await page.evaluate(()=>window.lastCopy),record);
  const downloading=page.waitForEvent("download");
  await click("#saveRecord");
  const file=await downloading;
  same(file.suggestedFilename(),"langton-entry.txt");
  const chunks=[];for await (const s of await file.createReadStream()) chunks.push(s);
  same(Buffer.concat(chunks).toString("utf8").replace(/^\ufeff/,"").replace(/\r\n/g,"\n"),record);
  await file.delete();
  await page.keyboard.press("Escape");
  await click("#entryNotes summary");
  await click('[data-open="guide"]');assert.ok((await txt("#wordGuide")).includes(w));
  await click("#guide summary");await layout(page,"guide");await click("#guide [data-close]");
  await loc("#tab-entry").focus();await page.keyboard.press("ArrowRight");
  same(await loc("#tab-budget").getAttribute("aria-selected"),"true");
  await layout(page,"budget");await shot(page,"desktop-budget");
  await eqText("#answer","484,964");await eqText("#used","3,823");
  await eqText("#mask","0x597F");await eqText("#blackCount","11 格");
  await eqText("#anchor","(-1182, -1165)");await eqText("#minN",521);
  await eqText("#thUnique","B ≥ 3,824");
  same(await loc("#stamp button.dark").count(),11);
  await click('[data-cell="0"]');await eqText("#cellInfo","(-1182, -1165) · 黑格");
  await click('[data-step="rayN"][data-delta="1"]');
  await eqText("#anchor","(-1184, -1167)");await eqText("#answer","484,964");
  await eqText("#cellInfo","(-1184, -1167) · 黑格");
  await fill("#rayN","520");assert.ok(await visible("#rayError"));
  assert.ok(await loc('[data-record="budget"]').isDisabled());
  await click("#minRay");await eqText("#anchor","(-1182, -1165)");
  await click('[data-budget="3822"]');await eqText("#answer","484,844");await eqText("#mask","0x453A");
  await click('[data-budget="3824"]');await eqText("#answer","485,076");
  await click('[data-r="10"]');await eqText("#anchor","(-11, 6)");
  await eqText("#answer","7,701");await eqText("#used","279");await eqText("#mask","0xBD9F");
  await eqText("#thValue","B ≥ 281");
  await click('[data-budget="281"]');await eqText("#answer","7,744");await eqText("#anchor","(-137, -108)");
  await click('[data-r="56073"]');await eqText("#answer","485,516");
  await eqText("#thValue","B ≥ 3,827");await eqText("#thUnique","B ≥ 3,828");
  await eqText("#minN",522);await click('[data-choice="1"]');
  await eqText("#anchor","(-7229, -7200)");await eqText("#used","3,827");
  await click('[data-choice="0"]');await eqText("#used","3,823");await eqText("#mask","0x597F");
  await shot(page,"desktop-tie");
  await fill("#B",255);await fill("#r",37);await eqText("#answer","14,707");
  await click('[data-choice="1"]');await eqText("#mask","0xABBF");await eqText("#used","252");
  await fill("#B","0");await fill("#r","1");await eqText("#answer","0");
  assert.ok(!(await visible("#thresholdBoxes")));
  await fill("#r","0");assert.ok(await visible("#qError"));assert.ok(!(await visible("#queryResults")));
  await fill("#r","5");await fill("#B","９，００７，１９９，２５４，７４０，９９３");await click("#calculate");
  await eqText("#answer","9,007,199,254,740,993");
  await fill("#B","1e16");assert.ok(await visible("#qError"));
  await click('[data-r="1000000000000000000000000"]');
  await eqText("#answer",(6n*10n**24n+149078n).toLocaleString("en-US"));
  const n=10n**40n+3n;
  await fill("#rayN",n);await eqText("#anchor","("+(-140n-2n*n)+", "+(-123n-2n*n)+")");
  await click('[data-record="budget"]');record=await value("#recordText");
  assert.ok(record.includes("当前 Y 下标 n = "+n));assert.ok(record.includes("M_r(B) = "+(6n*10n**24n+149078n)));
  same(record.split("\n").filter(s=>/^\(-?\d+, -?\d+\)$/.test(s)).length,11);
  await click("#record [data-close]");
  await layout(page,"large budget");await shot(page,"desktop-large");
  console.log("PASS. Desktop controls, exact answers, playback, canvas pixels, dialogs, copy stub and TXT.");
}

async function testWidths(page) {
  for (const width of [1440,1366,1100,960,931,930,820,740,640,575,571,570,540,431,390,386,375,360,320]) {
    await page.setViewportSize({width,height:800});
    await page.evaluate(()=>{
      document.getElementById("tab-entry").click();
      document.querySelector('[data-m="17"]').click();
    });
    await layout(page,"entry "+width);
    const stable=await page.evaluate(()=>{
      const e=id=>document.getElementById(id);
      const top=e("board").getBoundingClientRect().top;
      e("time").value=210;e("time").dispatchEvent(new Event("input"));
      return [top,e("board").getBoundingClientRect().top];
    });
    assert.ok(Math.abs(stable[0]-stable[1])<1,"board shifted during playback at "+width);
    await page.evaluate(()=>{
      document.getElementById("tab-budget").click();
      document.querySelector('[data-r="56073"]').click();
    });
    await layout(page,"tie "+width);
    if ([1366,930,640,390,320].includes(width)) {
      await page.evaluate(()=>{
        document.querySelector('[data-r="1000000000000000000000000"]').click();
      });
      await layout(page,"huge r "+width);
      await page.evaluate(()=>{
        for (const [id,count] of [["r",112],["B",135]]) {
          const e=document.getElementById(id);e.value="9".repeat(count);e.dispatchEvent(new Event("input"));
        }
      });
      await layout(page,"135 digits "+width);
      await page.evaluate(()=>{
        document.getElementById("tab-entry").click();
        const e=document.getElementById("mass");e.value="513";e.dispatchEvent(new Event("input"));
      });
      await layout(page,"compressed "+width);
      await page.evaluate(()=>{
        document.querySelector('[data-m="10"]').click();
      });
      await layout(page,"infeasible "+width);
    }
  }
  console.log("PASS. Nineteen viewport widths from 320 to 1440 CSS pixels.");
}
async function testTouch(page) {
  await layout(page,"touch");
  await shot(page,"touch-entry");
  await page.locator('[data-m="11"]').tap();
  await page.locator("#jump").tap();
  same(await page.locator("#timeNow").textContent(),"35");
  await page.locator("#tab-budget").tap();
  await shot(page,"touch-budget");
  await page.locator("#toRows").tap();
  await page.locator('[data-budget="3822"]').tap();
  same(await page.locator("#answer").textContent(),"484,844");
  assert.ok(await page.locator("#winnerTitle").evaluate(e=>e.getBoundingClientRect().top>=-1));
  await page.locator('[data-cell="1"]').tap();
  assert.ok((await page.locator("#cellInfo").textContent()).includes("黑格"));
  await page.locator('[data-record="budget"]').tap();
  await layout(page,"touch record");
  await page.locator("#record [data-close]").tap();
  console.log("PASS. Touch emulation and high-DPI canvas at 390 x 844.");
}
async function main() {
  const browser=await chromium.launch({
    ...(exe?{executablePath:exe}:{}),headless:true,
    args:["--disable-background-networking","--disable-sync","--no-first-run","--renderer-process-limit=2"]
  });
  try {
    const desktop=await pageFrom(browser,1440,900);
    await testDesktop(desktop);
    await testWidths(desktop);
    await desktop.context().close();
    const mobile=await pageFrom(browser,390,844,true);
    await testTouch(mobile);
    await mobile.context().close();
    assert.deepEqual(issues,[]);
    console.log("PASS. Layout checks:",inspected);
    console.log("PASS. Local file, offline contexts, no external requests and no page errors.");
    console.log("Chromium-family engine",browser.version());
  } finally {
    await browser.close();
    if (issues.length) console.error(issues.slice(0,5));
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
