const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,url,out,a,b]=process.argv;fs.mkdirSync(out,{recursive:true});const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await pg.goto(url);await pg.waitForFunction(()=>window.ready);
for(let k=+a;k<+b;k++){const f=`${out}/${String(k).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;await pg.evaluate(t=>seek(t),k/30);await pg.screenshot({path:f,type:'jpeg',quality:92})}
await br.close()})();
