// node render3.js page outdir fps from to scale [step] — loads the filmed frame before every animation frame
const {chromium}=require('playwright');const [,,url,out,fps,i0,i1,sc,st]=process.argv;const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:+sc});const e=[];p.on('pageerror',x=>e.push(x.message));
await p.goto(url);await p.waitForFunction(()=>window.ready===true,null,{timeout:30000});
for(let i=+i0;i<+i1;i+=+(st||1)){const f=`${out}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;const cf='/tmp/claude-0/s/169527417461/scratchpad/blu/fr60/'+String(i).padStart(4,'0')+'.jpg';while(!fs.existsSync(cf)||fs.statSync(cf).size<1e5)await new Promise(q=>setTimeout(q,1000));const r=await p.evaluate(async t=>{await FRAME(t);const s=seek(t);return s&&s.err},i/(+fps));if(r)e.push(i+': '+r);await p.screenshot({path:f+'.tmp.jpg',type:'jpeg',quality:+sc<1?84:95});fs.renameSync(f+'.tmp.jpg',f)}
if(e.length)console.log('ERR',JSON.stringify(e.slice(0,9)));await b.close()})();
