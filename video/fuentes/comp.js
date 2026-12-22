const {chromium}=require('playwright');const fs=require('fs');const pad=n=>String(n).padStart(4,'0');
// plates: pl/NNNN.jpg|png (24 fps, absolute frame index)
const src=f=>{for(const e of['png','jpg'])if(fs.existsSync(`${__dirname}/pl/${pad(f)}.${e}`))return`pl/${pad(f)}.${e}`;return'fr/end2.png'};
(async()=>{const [,,list,out]=process.argv;const fr=list.includes('-')?(()=>{const[a,b,m,k]=list.split(/[-:/]/).map(Number);const r=[];for(let i=a;i<b;i++)if(!k||i%k==m)r.push(i);return r})():list.split(',').map(x=>Math.round(x*24));
const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/comp.html');await p.evaluate(()=>window.ready);
for(const f of fr){const o=`${out}/${pad(f)}.jpg`;if(fs.existsSync(o))continue;await p.evaluate(([t,a])=>frame(t,a),[f/24,src(f)]);await p.screenshot({path:o,type:'jpeg',quality:96})}
await b.close()})()
