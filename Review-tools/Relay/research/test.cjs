const {chromium}=require("playwright"),path=require("node:path"),assert=require("node:assert/strict"),{pathToFileURL}=require("node:url");
(async()=>{
const b=await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe",args:["--disable-background-networking"]})
try{
 const p=await b.newPage({offline:true,viewport:{width:1170,height:950}})
 const errors=[];p.on("pageerror",e=>errors.push(e.message))
 await p.goto(pathToFileURL(path.resolve("../../../outputs/Threadline Relay/index.html")).href)
 assert.deepEqual(errors,[])
 let n=0
 for(const name of ["Recovered","Still outside","Retained","Displaced","Other gains"]){
   await p.selectOption("#group",name)
   const cnt=Number((await p.innerText("#position")).split(" of ")[1])
   for(let j=0;j<cnt;j++){
     assert.equal(await p.locator("#matrix button").count(),49)
     assert.equal(await p.locator("canvas").count(),3)
     assert((await p.innerText("#rank")).includes("Relay"))
     await p.locator("#matrix button").nth(1).click()
     await p.click("#next");n++
   }
 }
 assert.equal(n,22);assert.deepEqual(errors,[])
 await p.setViewportSize({width:390,height:850})
 assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
 console.log("All 22 cases and mobile width verified")
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
