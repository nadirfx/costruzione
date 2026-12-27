// Usage: node render_overlay.js <plan.json> <outdir> <fps> <n_frames> [mode]
// mode "layout": prints text widths needed by the planner (stdin JSON list of [font,text]) and exits.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
  const [planPath,out,fps,n,mode]=process.argv.slice(2);
  const plan=JSON.parse(fs.readFileSync(planPath,'utf8'));
  const br=await chromium.launch();
  const p=await br.newPage({viewport:{width:plan.W,height:plan.H},deviceScaleFactor:plan.scale||1});
  await p.goto('file://'+path.join(__dirname,'overlay.html'));
  await p.waitForFunction(()=>window.ready===true,null,{timeout:20000});
  const fontOk=await p.evaluate(()=>['600 30px IS','100px IK','100px SFH','100px SFB','100px SFX','100px NY'].every(f=>document.fonts.check(f)));
  if(!fontOk){console.error('FONT_MISSING');process.exit(3)}
  if(mode==='layout'){
    const req=JSON.parse(fs.readFileSync(0,'utf8'));
    const res=await p.evaluate(r=>r.map(([f,t])=>window.measure(f,t)),req);
    console.log(JSON.stringify(res));await br.close();return}
  await p.evaluate(pl=>window.load(pl),plan);
  if(mode==='boxes'){console.log(JSON.stringify(await p.evaluate(()=>window.boxes())));await br.close();return}
  fs.mkdirSync(out,{recursive:true});
  const vp={width:plan.W,height:plan.H};
  for(let i=0;i<+n;i++){
    const f=path.join(out,String(i).padStart(5,'0')+'.png');if(fs.existsSync(f))continue;
    await p.evaluate(t=>window.seek(t),i/(+fps));
    const el=await p.$('#c');await el.screenshot({path:f,omitBackground:true});
    if(i%(+process.env.JARVIS_LIVE_EVERY||60)===0)console.log('frame',i)
  }
  await br.close();console.log('done')
})().catch(e=>{console.error(e);process.exit(1)});
