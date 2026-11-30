// Render a day's stories: node stories/engine/render.js stories/<day>/data.json
// Writes stories/<day>/storia-NN.mp4 (1080x1920, 6 s, 30 fps) and storia-NN.jpg (cover).
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');const {execFileSync}=require('child_process');
const ROOT=path.resolve(__dirname,'..');const data=path.resolve(process.argv[2]);const dayDir=path.dirname(data);
const MIME={'.html':'text/html','.json':'application/json','.ttf':'font/ttf','.js':'text/javascript'};
const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
(async()=>{await new Promise(r=>srv.listen(0,r));const port=srv.address().port;const n=JSON.parse(fs.readFileSync(data)).slides.length;
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});pg.on('pageerror',e=>console.log('ERR',e.message));
 const rel=path.relative(ROOT,data);const FPS=30,DUR=6;
 for(let i=0;i<n;i++){const tmp=path.join(dayDir,`.fr${i}`);fs.rmSync(tmp,{recursive:true,force:true});fs.mkdirSync(tmp);
  await pg.goto(`http://localhost:${port}/engine/story.html?d=/${rel}&i=${i}`);await pg.waitForFunction(()=>window.ready,null,{timeout:60000});
  for(let f=0;f<FPS*DUR;f++){await pg.evaluate(t=>renderAt(t),f/FPS);await pg.screenshot({path:`${tmp}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}
  const nn=String(i+1).padStart(2,'0');
  execFileSync('ffmpeg',['-v','error','-y','-framerate',String(FPS),'-i',`${tmp}/%04d.jpg`,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',path.join(dayDir,`storia-${nn}.mp4`)]);
  fs.copyFileSync(`${tmp}/0150.jpg`,path.join(dayDir,`storia-${nn}.jpg`));fs.rmSync(tmp,{recursive:true,force:true});console.log('ok',nn)}
 await b.close();srv.close()})();
