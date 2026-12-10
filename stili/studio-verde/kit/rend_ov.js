const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [out,a,b]=process.argv.slice(2);const br=await chromium.launch();const p=await br.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
await p.goto('file:///tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/t3d/www/lez2.html');await p.waitForFunction(()=>window.ready===true);
for(let i=+a;i<+b;i++){const f=`${out}/${String(i).padStart(4,'0')}.png`;if(fs.existsSync(f))continue;await p.evaluate(t=>seek(t),i/60);await p.screenshot({path:f,omitBackground:true})}
await br.close();console.log('done',a,b)})();
