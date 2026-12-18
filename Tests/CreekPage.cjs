// Approve only a headless browser with a disposable profile and file-local URLs.
const {chromium}=require("playwright"),{join,resolve}=require("node:path");
const {pathToFileURL}=require("node:url"),assert=require("node:assert/strict");
const base=resolve(__dirname,"..");
async function test(){
  const browser=await chromium.launch({headless:true,executablePath:process.env.MOSS_EDGE,
    args:["--disable-background-networking","--disable-component-update","--no-first-run","--disable-gpu","--mute-audio"]});
  try{
    for(const [width,height] of [[1440,900],[390,844],[768,900]]){
      const page=await browser.newPage({viewport:{width,height},offline:true});
      const issues=[];
      page.setDefaultTimeout(9500);
      page.on("pageerror",e=>issues.push(e.message));
      page.on("console",msg=>{if(msg.type()==="error")issues.push(msg.text())});
      page.on("request",req=>{if(!req.url().startsWith("file:"))issues.push(req.url())});
      await page.goto(pathToFileURL(join(base,"溪岸试走.html")).href);
      const metrics=await page.evaluate(()=>[document.body.scrollWidth,film.videoWidth,film.duration,
         film.error?.message,document.getElementById("land").children.length,window.creekTrace?.path.length]);
      console.log(width,metrics,issues);
      assert.equal(metrics[0],width);assert.equal(metrics[1],1920);assert.equal(metrics[2],20);
      assert.equal(metrics[4],4);assert.equal(metrics[5],600);
      await page.locator("[data-at='4.42']").click();
      await page.waitForFunction(()=>film.currentTime>4.44&&!film.paused);
      await page.evaluate(()=>{film.pause();film.currentTime=7.2});
      await page.waitForFunction(()=>!film.seeking&&document.getElementById('phase').textContent==="合爪");
      assert.equal(await page.locator("[data-at='4.42']").getAttribute('aria-pressed'),"true");
      await page.evaluate(()=>window.scrollTo({top:0,behavior:"instant"}));
      await page.screenshot({path:join(base,"Proof/PlayCreek/Review-"+width+".png")});
      await page.locator("[data-pose=stride]").click();
      await page.waitForFunction(()=>["studio","field"].every(id=>document.getElementById(id).src.includes("stride")&&document.getElementById(id).naturalWidth===1920));
      assert.match(await page.locator('#returned').getAttribute('href'),/stride-returned/);
      assert.equal(await page.evaluate(()=>document.body.scrollWidth),width);
      assert.deepEqual(issues,[]);
      await page.close();
    }
  }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
