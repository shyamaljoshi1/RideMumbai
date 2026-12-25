// close-ups of the rider: node close.js out.png "x,y,z>tx,ty,tz>fov>kit>view" ... (bike-local coordinates) tiled 2 across
const {chromium}=require('playwright');(async()=>{const [,,out,...cs]=process.argv;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:900,height:700}});p.on('pageerror',e=>console.log('E',e.stack.slice(0,400)));p.on('console',m=>{const t=m.text();if(!/ReadPixels|GPU stall/.test(t)&&m.type()!=='log')console.log(t.slice(0,300))});
await p.goto('http://localhost:8123/index.html?q=mid&at=72.8236,18.9355,350');await p.waitForFunction(()=>window.__g);await p.evaluate(()=>{__g.G.hold=1;document.body.classList.add('bare');__g.pr=__g.post.render});
for(let i=0;i<60;i++){await p.evaluate(async()=>{const m=await import('./js/main.js');__g.post.render=()=>{};for(let i=0;i<6;i++)m.frame(.05);__g.post.render=__g.pr});await p.waitForTimeout(100);if(await p.evaluate(()=>__g.G.mode=='ride'))break}
let i=0;for(const c of cs){await p.evaluate(async c=>{const [a,t,f,k,v]=c.split('>');const m=await import('./js/main.js'),B=__g.bike;B.setKit(+k);B.view=+(v??1);const A=a.split(',').map(Number),T=t.split(',').map(Number);B.camera=(cam)=>{B.g.updateMatrixWorld();const q=cam.position.clone().set(...A).applyMatrix4(B.g.matrixWorld),w=q.clone().set(...T).applyMatrix4(B.g.matrixWorld);cam.position.copy(q);cam.lookAt(w);cam.near=.03;cam.fov=+f;cam.updateProjectionMatrix()};m.frame(.02);m.frame(.02)},c);await p.screenshot({path:`work/_c${i++}.png`})}await b.close();
require('child_process').execSync(`cd work && ../venv/bin/python -c "
from PIL import Image
I=[Image.open(f'_c{i}.png') for i in range(${cs.length})];r=(len(I)+1)//2
o=Image.new('RGB',(1800,700*r))
for i,x in enumerate(I): o.paste(x,(i%2*900,i//2*700))
o.save('${out}'.split('/')[-1])"`)})()
