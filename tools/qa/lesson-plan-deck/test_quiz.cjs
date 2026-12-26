/* Optional browser check for the generated, local demo only. No network or real accounts. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
  const folder=path.resolve(process.argv[2]);
  const launch={headless:true};
  if(process.env.QUIZ_BROWSER) launch.executablePath=process.env.QUIZ_BROWSER;
  const browser=await chromium.launch(launch);
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},offline:true});
    const failures=[];
    page.on("request",r=>{if (!r.url().startsWith("file:")) failures.push(r.url());});
    page.on("pageerror",e=>failures.push(e.message));
    const read=name=>page.goto(pathToFileURL(path.join(folder,name+".html")).href);
    const press=k=>page.keyboard.press(k);
    const tap=text=>page.getByRole("button",{name:text,exact:true}).click({timeout:3000});
    const noOverflow=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
    const capture=async name=>{
      if(name.startsWith("互动")) assert(await page.evaluate(()=>document.body.scrollHeight<=innerHeight));
      if(!process.env.QUIZ_CAPTURE) return;
      await page.evaluate(()=>document.fonts.ready);
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const headerCount=await page.locator("header").count();
      assert.equal(headerCount,1);
      assert.equal(await page.locator("main").count(),1);
      await page.screenshot({path:path.join(process.env.QUIZ_CAPTURE,name+".png"),fullPage:!name.startsWith("投屏")});
      console.log(name,await page.evaluate(()=>({headers:document.querySelectorAll("header").length,bodyHeight:document.body.scrollHeight,headTop:document.querySelector("header").getBoundingClientRect().top})));
    };
    await read("课堂互动答题（含答案）");
    for (const [width,height] of [[390,844],[1280,720]]){
      await page.setViewportSize({width,height});
      await noOverflow();
      await capture("投屏"+width);
    }
    assert(await page.locator("#answer").isHidden());
    assert(await page.locator("#actions button").isDisabled());
    await press("a"); await press("Enter");
    assert.match(await page.innerText("#verdict"),/正确选项是 B/);
    assert.match(await page.innerText("#cite"),/第 3 页/);
    assert.equal(await page.locator("#options button:disabled").count(),4);
    await capture("互动讲评");
    await press("Enter"); await capture("互动第二题");await press("3"); await tap("确认答案");
    assert.match(await page.innerText("#verdict"),/答对/);
    await capture("互动第二题讲评");await tap("下一题"); await page.locator("#options button").nth(1).click();
    await tap("确认答案"); await tap("下一题");
    await tap("查看讲评");await capture("互动简答"); await tap("已经掌握");
    assert.match(await page.innerText("#question"),/3 \/ 4/);
    await capture("互动完成"); await tap("只练错题");assert.equal(await page.innerText("#number"),"1 / 1");
    await press("b");await press("Enter");await tap("查看结果");
    assert.match(await page.innerText("#question"),/1 \/ 1/);
    await tap("全部重来");assert.equal(await page.innerText("#number"),"1 / 4");
    for (const name of ["学生练习卷","教师讲评"]){
      await read(name);
      assert.equal(await page.locator("section").count(),4);
      assert.equal(await page.locator("aside").count(),name==="学生练习卷"?0:4);
      await page.emulateMedia({media:"print"});
      const bytes=await page.pdf({format:"A4",preferCSSPageSize:true});
      const count=(bytes.toString("latin1").match(/\/Type\s*\/Page\b/g)||[]).length;
      assert.ok(count>=1&&count<=2);
      console.log(name,count,"A4 page(s)");
      await capture(name);
    }
    assert.deepEqual(failures,[]);
    console.log("Offline quiz OK");
  }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
