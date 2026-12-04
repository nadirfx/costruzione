// node renderpunto.js url outdir fromFrame toFrame  -> 3 subframes per 60fps frame, centred on k/60
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [url,out,a,b]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await pg.goto(url);await pg.waitForFunction(()=>window.ready===true,null,{timeout:30000});
for(let k=+a;k<+b;k++)for(let s=0;s<3;s++){const j=3*k+s;const f=`${out}/${String(j).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;
 const T=k/60+(s-1)/180;await pg.evaluate(T=>window.seek(T),T);await pg.screenshot({path:f,type:'jpeg',quality:93})}
await br.close();console.log('done',a,b)})();
