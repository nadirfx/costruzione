// the database Jarvis expects, backed by the files of this computer: the server pushes, the page redraws
{const D=new Map(),SD=[],SC=[];let pronto=false;
const snap=p=>({id:p.split('/')[1],exists:D.has(p),data:()=>D.get(p)}),qs=c=>({docs:[...D.keys()].filter(p=>p.startsWith(c+'/')).map(snap)});
const post=(p,d)=>fetch('/doc/'+p,{method:'POST',body:JSON.stringify(d)}).then(r=>{if(!r.ok)throw new Error('non salvato')});
const fa=(f,v)=>{try{f(v)}catch(e){console.error(e)}};
const doc=p=>({onSnapshot(f){const o={p,f};SD.push(o);if(pronto)queueMicrotask(()=>fa(f,snap(p)));return()=>SD.splice(SD.indexOf(o),1)},
 async get(){if(!p.startsWith('storia/'))return snap(p);const r=await fetch('/doc/'+p);return r.ok?{exists:true,data:(d=>()=>d)(await r.json())}:{exists:false,data:()=>null}},set:d=>post(p,d),delete:()=>post(p,null)});
const db={doc,collection:c=>({onSnapshot(f){const o={c,f};SC.push(o);if(pronto)queueMicrotask(()=>fa(f,qs(c)));return()=>SC.splice(SC.indexOf(o),1)},add:async d=>{const id='n'+Date.now()+Math.floor(performance.now()%1*1e6);await post(c+'/'+id,d);return{id}}})};
const ev=new EventSource('/eventi');ev.onmessage=e=>{const m=JSON.parse(e.data);if(m.tutto){D.clear();for(const k in m.tutto)D.set(k,m.tutto[k]);pronto=true;SD.slice().forEach(o=>fa(o.f,snap(o.p)));SC.slice().forEach(o=>fa(o.f,qs(o.c)));return}
 if(m.d===null)D.delete(m.p);else D.set(m.p,m.d);SD.slice().forEach(o=>{if(o.p===m.p)fa(o.f,snap(o.p))});const c=m.p.split('/')[0];SC.slice().forEach(o=>{if(o.c===c)fa(o.f,qs(c))})};
const conn=t=>{const e=document.getElementById('s-conn');if(e)e.textContent=t};ev.onopen=()=>setTimeout(()=>conn('In diretta dal Mac'),60);ev.onerror=()=>conn('Diretta ferma: riapri «Jarvis in diretta»');
window.JLOCAL=true;window.claude={use:async n=>n==='db'?db:null}}
