const {chromium}=require('playwright');(async()=>{
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-unsafe-webgpu','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:960,height:540}});
p.on('console',m=>console.log('C',m.text().slice(0,300)));p.on('pageerror',e=>console.log('E',e.message.slice(0,300)));
await p.goto('https://bikenyc.netlify.app/',{waitUntil:'domcontentloaded'});
for(let i=0;i<4;i++){await p.waitForTimeout(12000);try{await p.screenshot({path:`r${i}.png`,timeout:10000});console.log(i,(await p.evaluate(()=>document.body.innerText.slice(0,500))).replace(/\n/g,'|'))}catch(e){console.log('x',e.message.slice(0,80))}
if(i==1)await p.keyboard.press('Enter')}
await b.close()})()
