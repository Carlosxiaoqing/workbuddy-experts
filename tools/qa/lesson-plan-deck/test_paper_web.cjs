/* Run only against locally generated science demo pages. No real user profile. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
  const folder=path.resolve(process.argv[2]);
  const launch={headless:true};
  if(process.env.QUIZ_BROWSER) launch.executablePath=process.env.QUIZ_BROWSER;
  const browser=await chromium.launch(launch);
  try {
    const page=await browser.newPage({viewport:{width:1280,height:720},offline:true});
    const failures=[];
    page.on("request",r=>{if (!r.url().startsWith("file:")) failures.push(r.url());});
    page.on("pageerror",e=>failures.push(e.message));
    const read=name=>page.goto(pathToFileURL(path.join(folder,name+".html")).href);
    const press=k=>page.keyboard.press(k);
    const tap=text=>page.getByRole("button",{name:text,exact:true}).click({timeout:3000});
    const capture=async name=>{
      await page.evaluate(()=>document.fonts.ready);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      if(process.env.QUIZ_CAPTURE) await page.screenshot({path:path.join(process.env.QUIZ_CAPTURE,name+".png"),fullPage:true});
    };
    await read("课堂互动答题（含答案）");
    await capture("科学第7题");
    assert.match(await page.innerText("#kind"),/第 7 题/);
    await press("b"); await tap("确认答案");
    assert.match(await page.innerText("#verdict"),/正确选项是 A/);
    await tap("下一题");
    assert.match(await page.innerText("#kind"),/多选/);
    await press("c"); await press("b"); await press("b"); await press("a");
    assert.equal(await page.locator("#options [aria-pressed=true]").count(),2);
    await tap("确认答案");assert.match(await page.innerText("#verdict"),/答对了/);
    await capture("科学第9题讲评");
    await tap("下一题");
    await page.locator("textarea").fill("A. 我的理解");
    await press("Enter"); assert(await page.locator("#answer").isHidden());
    await tap("查看讲评");assert.match(await page.innerText("#verdict"),/水蒸气/);
    await tap("已经掌握");await press("a");await tap("记录选择");
    assert.match(await page.innerText("#verdict"),/不计分/);
    await tap("查看结果");assert.match(await page.innerText("#question"),/2 \/ 3/);
    assert.match(await page.innerText("#explain"),/15（A）/);
    await capture("科学本轮汇总");
    await tap("只练错题");assert.match(await page.innerText("#kind"),/第 7 题/);
    assert.equal(await page.innerText("#number"),"1 / 1");
    await read("学生自主答题（无答案）");
    const payload=JSON.parse(await page.locator("#quiz").textContent());
    assert(payload.student);
    assert(payload.questions.every(q=>Object.keys(q).every(k=>["prompt","label","choices","multi"].includes(k))));
    assert(!/冰吸热后|来自空气|水蒸气|杯壁|PDF第/.test(await page.content()));
    await page.setViewportSize({width:390,height:844});
    await capture("科学学生自练");
    for(const answer of ["b","a",null,"a"]){
      if(answer){
        await press(answer);
        await tap("记录选择");
      }else{
        await page.locator("textarea").fill("学生作答");
        await tap("完成作答");
      }
      assert.match(await page.innerText("#verdict"),/自练版不提供答案/);
      assert.equal(await page.locator(".correct,.wrong").count(),0);
      await press("Enter");
    }
    assert.match(await page.innerText("#question"),/已练习 4 题/);
    assert.equal(await page.getByText("只练错题").count(),0);
    assert.deepEqual(failures,[]);
    console.log("Offline science sample, mixed grading, retries and no-key student page OK");
  }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
