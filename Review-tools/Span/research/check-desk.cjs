const {chromium}=require("playwright"),path=require("path"),fs=require("fs"),assert=require("node:assert/strict"),{pathToFileURL}=require("url");
(async()=>{
const b=await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe",args:["--disable-background-networking"]})
try{
 const p=await b.newPage({offline:true,viewport:{width:1160,height:910},acceptDownloads:true})
 const errors=[];p.on("pageerror",e=>errors.push(e.message))
 await p.goto(pathToFileURL(path.resolve("../../../outputs/Threadline Span/Span/Desk.html")).href)
 assert.deepEqual(errors,[])
 for(const [name,n] of [['Saddle',738],['Passage',751],['Relay',708],['Span',720],['Bounded',717]]){
   await p.selectOption("#method",name)
   assert.equal(await p.innerText('#of'),'of '+n)
   const stats=await p.evaluate(()=>{let ids=active().flatMap(x=>x[2].map(r=>r[0]));return [ids.length,new Set(ids).size,ids.every(k=>atob(images[k]).length===2625)]})
   assert.deepEqual(stats,[1375,1375,true])
   await p.locator("article button").first().click()
   const dl=p.waitForEvent('download')
   await p.click('#save')
   const dest=await (await dl).path();const text=fs.readFileSync(dest,'utf8').trim().split(/\r?\n/)
   assert.equal(text.length,1376);assert(text[1].endsWith(',Continuous'))
   await p.locator('article').first().getByText('Clear').click()
   await p.click('#todo');await p.click('#prev')
   await p.fill('#jump',String(n));await p.press('#jump','Enter')
   assert(await p.isDisabled('#next'))
   console.log(name,n,stats)
 }
 await p.fill('#jump','1');await p.press('#jump','Enter')
 await p.screenshot({path:'desk-test.png'})
 await p.setViewportSize({width:390,height:855})
 assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
 assert.deepEqual(errors,[]);console.log('PASS')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

