const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,shot,t0,t1,out,step='1',w='1920',h='1080']=process.argv;const b=await chromium.launch({args:['--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto('file://'+__dirname+`/hax.html?w=${w}&h=${h}`);await p.waitForFunction('window.ready',null,{timeout:60000});
for(let f=Math.round(t0*24);f<Math.round(t1*24);f+=+step){const o=`${out}/${String(f).padStart(4,'0')}.jpg`;if(fs.existsSync(o))continue;const T=Date.now();
const d=await p.evaluate(([s,t])=>{draw(s,t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)},[shot,f/24]);fs.writeFileSync(o,Buffer.from(d.split(',')[1],'base64'));if(f%12==0)console.log(shot,f,Date.now()-T)}
await b.close()})()
