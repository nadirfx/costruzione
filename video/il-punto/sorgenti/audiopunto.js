const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8805/punto_audio.html');
for(const m of ['full','sfx']){const s=await pg.evaluate(m=>renderAudio(m),m);fs.writeFileSync(`punto_${m}_raw.wav`,Buffer.from(s,'base64'))}
console.log('errors',errs);await b.close()})();
