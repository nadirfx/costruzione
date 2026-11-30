// Render a day's stories: node stories/engine/render.js stories/<day>/data.json
// Writes stories/<day>/storia-NN.jpg: high-quality still, 2160x3840 (2x of 1080x1920), JPEG q96.
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');const {execFileSync}=require('child_process');
const ROOT=path.resolve(__dirname,'..');const data=path.resolve(process.argv[2]);const dayDir=path.dirname(data);
const MIME={'.html':'text/html','.json':'application/json','.ttf':'font/ttf','.js':'text/javascript'};
const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
(async()=>{await new Promise(r=>srv.listen(0,r));const port=srv.address().port;const n=JSON.parse(fs.readFileSync(data)).slides.length;
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});pg.on('pageerror',e=>console.log('ERR',e.message));
 const rel=path.relative(ROOT,data);await pg.setViewportSize({width:1080,height:1920});
 const pg2=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});pg2.on('pageerror',e=>console.log('ERR',e.message));
 for(let i=0;i<n;i++){const nn=String(i+1).padStart(2,'0');
  await pg2.goto(`http://localhost:${port}/engine/story.html?d=/${rel}&i=${i}`);await pg2.waitForFunction(()=>window.ready,null,{timeout:60000});
  const ov=await pg2.evaluate(()=>{renderAt(4.2);return window.overflow});if(ov)console.log('ATTENZIONE testo troppo lungo nella storia',nn);await pg2.screenshot({path:path.join(dayDir,`storia-${nn}.jpg`),type:'jpeg',quality:96});console.log('ok',nn)}
 await b.close();srv.close()})();
