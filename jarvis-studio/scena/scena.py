#!/usr/bin/env python3
"""Scena viva: motion design written scene by scene and seen at once in Jarvis.

    scena.py <folder> monta                       -> <folder>/index.html, the page the renderer uses
    scena.py <folder> pubblica [file] [stato]     -> work/sync/<id>/scena__base.json + live__scene.json (then db_write_files)
    scena.py <folder> controlla [passo]           -> Instagram safe zone, off-centre text and scene errors, every `passo` seconds
    scena.py <folder> guarda <out.jpg> t t t …     -> contact sheet with the safe zone drawn on it

folder: progetto.json {id,nome,W,H,fps,dur,immagini:{nome:{file,url}},audio,font:{AN:{file,url},…}}, comune.js (helpers of this video),
dati.js (heavy data, optional), scene/NN-nome.js, each one an object literal  {t:…, nome:'…', dir:[1,0], colpi:[…], d(t){…}}
"""
import glob, json, os, re, subprocess, sys, time
QUI = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(QUI, '..', 'engine')
rd = lambda p: open(p, encoding='utf8').read() if os.path.exists(p) else ''


def carica(d):
    P = json.load(open(d + '/progetto.json', encoding='utf8'))
    F = sorted(glob.glob(d + '/scene/*.js'))
    return P, [{'file': os.path.basename(f), 'code': rd(f).strip().rstrip(';')} for f in F]


def monta(d):
    P, S = carica(d)
    W8 = dict(AN='400', SFM='500', SFS='600', SFH='800', SFB='900', SFBI='900;font-style:italic', NYI='400;font-style:italic', NYH='800;font-style:italic')
    ff = ''.join(f"@font-face{{font-family:{k};src:url({v['file']});font-weight:{W8.get(k, '400')}}}" for k, v in P['font'].items())
    sc = lambda i, s: f"<script>try{{SCENA({i},(\n{s['code']}\n))}}catch(e){{ERR.push('{s['file']}: '+e.message)}}</script>"
    h = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{ff}html,body{{margin:0;background:#000;overflow:hidden}}canvas{{display:block;width:{P['W']}px;height:{P['H']}px}}</style></head><body><canvas id="c"></canvas>
<script>window.ERR=[];addEventListener('error',e=>ERR.push(e.message))</script><script>{rd(d + '/dati.js')}</script><script>{rd(QUI + '/motore.js')}</script>
<script>AVVIA(document.getElementById('c'),{{W:{P['W']},H:{P['H']},dur:{P['dur']},w:{P['W']}*(window.devicePixelRatio||1)}})</script><script>{rd(d + '/comune.js')}</script>
{''.join(sc(i, s) for i, s in enumerate(S))}
<script>ORDINA();const _I={json.dumps({k: v['file'] for k, v in P['immagini'].items()})};
Promise.all([...Object.entries(_I).map(([n,f])=>new Promise((r,j)=>{{const i=new Image();i.onload=()=>{{IM[n]=i;r()}};i.onerror=()=>{{ERR.push('manca '+f);r()}};i.src=f}})),...{json.dumps(list(P['font']))}.map(f=>document.fonts.load(F(f,40)))]).then(()=>{{if(window.PRONTO)PRONTO();seek(0);window.ready=true}});const _CL={json.dumps(P.get('clip'))};window.FRAME=async t=>{{if(!_CL)return;const n=Math.min(_CL.n-1,Math.floor(t*_CL.fps+1e-4)),im=new Image();im.src='file://'+_CL.dir+'/'+String(n).padStart(4,'0')+'.jpg';if(VF&&VF._n===n)return;await im.decode();im._n=n;VF=im}}</script></body></html>"""
    open(d + '/index.html', 'w', encoding='utf8').write(h)
    return P, S


def b64(f):
    """Anton cut down to the letters we use, small enough for the database."""
    if not f or not os.path.exists(f): return ''
    import base64; o = '/tmp/anton_sub.woff2'
    try: subprocess.run([sys.executable, '-m', 'fontTools.subset', f, '--unicodes=U+0020-007E,U+00A0-00FF,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2026,U+20AC,U+00D7', '--flavor=woff2', '--output-file=' + o], check=True, capture_output=True)
    except Exception: o = f
    return base64.b64encode(open(o, 'rb').read()).decode()


def diff(old, new, m=70):
    # only the piece that changed in every line, with a little context around it
    import difflib
    a, b = (old or '').split('\n'), new.split('\n'); D = []
    if old is None: return D
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': continue
        for p, q in __import__('itertools').zip_longest(a[i:j], b[k:l], fillvalue=''):
            u = len(os.path.commonprefix([p, q])); v = len(os.path.commonprefix([p[u:][::-1], q[u:][::-1]])); s = max(0, u - m)
            cut = lambda t: (('…' if s else '') + t[s:min(len(t), len(t) - v + m)][:520] + ('…' if v > m else '')) if t else ''
            D.append([cut(p), cut(q)])
    return D[:8]


def pubblica(d, focus=None, stato='sto animando', nota=''):
    P, S = monta(d); out = os.path.join(ENG, 'work', 'sync', P['id']); os.makedirs(out, exist_ok=True)
    rp = out + '/scena_rev.json'; R = json.load(open(rp)) if os.path.exists(rp) else {'rev': 0, 'st': {}, 'code': {}}
    R['rev'] += 1; ts = [(float(re.search(r'\bt\s*:\s*([\d.]+)', s['code']).group(1)), s) for s in S]; ts.sort(key=lambda q: q[0])
    L = []
    for i, (t, s) in enumerate(ts):
        f = s['file']; old = R['code'].get(f); new = s['code']
        if f == focus: R['st'][f] = stato
        elif R['st'].get(f, '').startswith('sto'): R['st'][f] = 'fatta'
        righe = [] if old is None else [k for k, r in enumerate(new.split('\n')) if r not in set(old.split('\n'))]
        n = re.search(r"\bnome\s*:\s*'((?:[^'\\]|\\.)*)'", new); fine = ts[i + 1][0] if i + 1 < len(ts) else None
        L.append({'f': f, 'n': n.group(1).replace("\\'", "'") if n else f, 't': t, 'end': fine or float((re.search(r'\bfine\s*:\s*([\d.]+)', new) or [0, P['dur']])[1]), 'st': R['st'].get(f, 'fatta'), 'code': new, 'righe': righe[:200] if f == focus else [], 'diff': diff(old, new) if f == focus else [], 'meno': 0 if old is None else sum(r not in set(new.split('\n')) for r in old.split('\n'))})
        R['code'][f] = new
    fo = next((q for q in L if q['f'] == focus), None)
    r = node('file://' + os.path.abspath(d) + '/index.html', 'c', .25, P['dur'])
    try: q = json.loads(r.stdout)
    except Exception: q = {'fuori': {}, 'errori': {'pagina': r.stderr[-300:]}, 'avvisi': [], 'reg': []}
    suoni = json.loads(rd(d + '/suoni.json') or '[]'); clip = lambda k, w: sorted([max(0, round(e['a'], 2)), round(e['b'], 2), e['s'], w] for e in q['reg'] if e['k'] == k)
    json.dump({'id': P['id'], 'dur': P['dur'], 'tracks': [{'name': 'Video', 'color': '#7C8794', 'clips': [[l['t'], l['end'], l['n'], 'camera'] for l in L]}, {'name': 'Scritte', 'color': '#E6E9ED', 'clips': clip('l', 'grafico')},
        {'name': 'Parole chiave', 'color': P.get('colore', '#E3122B'), 'clips': clip('kw', 'grafico')}] + ([{'name': 'Suoni', 'color': '#FFB547', 'clips': suoni}] if suoni else []) + [{'name': 'Voce', 'color': '#34E27A', 'clips': [[0, P['dur'], 'Voce', 'mixer']]}]}, open(out + '/tracce.json', 'w'), ensure_ascii=False)
    prob = [f"{v['t']}s · {k}" for k, v in q['fuori'].items()] + [f'{k}: {v}' for k, v in q['errori'].items()] + q['avvisi'] + q.get('pagina', [])
    base = {'id': P['id'], 'W': P['W'], 'H': P['H'], 'fps': P['fps'], 'dur': P['dur'], 'motore': rd(QUI + '/motore.js'), 'dati': rd(d + '/dati.js'),
            'img': {k: v['url'] for k, v in P['immagini'].items() if v.get('url')}, 'font': {k: v['url'] for k, v in P['font'].items() if v.get('url')}, 'audio': P.get('audio_url') or None, 'clip': bool(P.get('clip')), 'anton': b64(P['font'].get('AN', {}).get('file') and d + '/' + P['font']['AN']['file'])}
    live = {'id': P['id'], 'rev': R['rev'], 'at': int(time.time() * 1000), 'comune': rd(d + '/comune.js'), 'scene': L, 'focus': [fo['t'], fo['end']] if fo else None, 'chi': focus or '', 'fuori': prob[:60]}
    # history: every version is kept (storia/<id>-<rev>), the page replays them with before/after
    H = json.load(open(out + '/live__storia.json')) if os.path.exists(out + '/live__storia.json') else {'id': P['id'], 'list': []}
    if fo: H['list'] = (H['list'] + [{'rev': R['rev'], 'at': live['at'], 'f': focus, 'n': fo['n'], 'nota': nota or stato, 't': fo['t'], 'fine': fo['end'], 'piu': len(fo['righe']), 'meno': fo.get('meno', 0), 'diff': fo.get('diff', [])}])[-24:]
    for l in L: l.pop('meno', None); l.pop('diff', None)
    json.dump({'base': base, 'scena': live}, open(f"{out}/storia__{P['id']}-{R['rev']}.json", 'w'), ensure_ascii=False); json.dump(H, open(out + '/live__storia.json', 'w'), ensure_ascii=False)
    json.dump(base, open(out + '/scena__base.json', 'w'), ensure_ascii=False); json.dump(live, open(out + '/live__scene.json', 'w'), ensure_ascii=False); json.dump(R, open(rp, 'w'), ensure_ascii=False)
    print('rev', R['rev'], '· base', os.path.getsize(out + '/scena__base.json') // 1024, 'KB · scene', os.path.getsize(out + '/live__scene.json') // 1024, 'KB ·', len(prob), 'problemi')


NODE = r"""
const {chromium}=require('playwright');const [,url,mode,a,dur,...ts]=process.argv;(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:mode==='g'?.4:.25});
const pe=[];p.on('pageerror',e=>pe.push(e.message));await p.goto(url);await p.waitForFunction(()=>window.ready===true,null,{timeout:25000}).catch(()=>pe.push('la pagina non parte'));
if(mode==='c'){const r=await p.evaluate(([st,D])=>{const O={},E={};for(let t=0;t<D;t+=st){const s=seek(t);if(s&&s.err)E[s.nome]=s.err+' @'+t.toFixed(2);for(const b of TXT)if(b.fuori){const k=(s.nome||'')+' · '+b.s;const q=O[k]=O[k]||{t:+t.toFixed(2),n:0,x0:9999,x1:0,y0:9999,y1:0};q.n++;q.x0=Math.min(q.x0,b.x0);q.x1=Math.max(q.x1,b.x1);q.y0=Math.min(q.y0,b.y0);q.y1=Math.max(q.y1,b.y1)}}return {fuori:O,errori:E,avvisi:ERR,reg:[...REG.values()]}},[+a,+dur]);r.pagina=pe;console.log(JSON.stringify(r))}
else{for(const t of ts){await p.evaluate(async t=>{await FRAME(t);const s=seek(t);if(s&&s.err)ERR.push(s.nome+': '+s.err);M.setTransform(Q,0,0,Q,0,0);M.fillStyle='rgba(0,120,255,.16)';M.fillRect(0,0,W,ZONA.y0);M.fillRect(0,ZONA.y1,W,H);M.fillRect(ZONA.bassoX,ZONA.bassoY,W,ZONA.y1-ZONA.bassoY);M.strokeStyle='#ff0';M.lineWidth=4;TXT.filter(b=>b.fuori).forEach(b=>M.strokeRect(b.x0,b.y0,b.x1-b.x0,b.y1-b.y0))},+t);await p.screenshot({path:`${a}_${t}.jpg`,type:'jpeg',quality:86})}console.log(JSON.stringify(pe.concat(await p.evaluate(()=>ERR))))}
await b.close()})()"""


def node(*a):
    return subprocess.run(['node', '-e', NODE, '--', *map(str, a)], capture_output=True, text=True)


def controlla(d, passo=.1):
    P, _ = monta(d); r = node('file://' + os.path.abspath(d) + '/index.html', 'c', passo, P['dur'])
    try: o = json.loads(r.stdout)
    except Exception: print(r.stdout, r.stderr[-600:]); return 1
    for k, q in o['fuori'].items(): print(f"FUORI ZONA {q['t']:6.2f}s  x {q['x0']:.0f}–{q['x1']:.0f}  y {q['y0']:.0f}–{q['y1']:.0f}  {k}")
    for k, e in o['errori'].items(): print('ERRORE', k, e)
    for e in o['avvisi'] + o['pagina']: print('ERRORE', e)
    bad = len(o['fuori']) + len(o['errori']) + len(o['avvisi']) + len(o['pagina']); print('zona sicura:', 'OK' if not bad else f'{bad} problemi'); return int(bad > 0)


def guarda(d, out, ts):
    from PIL import Image, ImageDraw
    monta(d); b = out.rsplit('.', 1)[0]; print(node('file://' + os.path.abspath(d) + '/index.html', 'g', b, 0, *ts).stdout.strip())
    I = [Image.open(f'{b}_{t}.jpg') for t in ts]; w, h = 270, 480; n = min(9, len(I)); s = Image.new('RGB', ((w + 6) * n, (h + 20) * ((len(I) - 1) // n + 1)), 'white'); q = ImageDraw.Draw(s)
    for i, im in enumerate(I): X, Y = (i % n) * (w + 6), (i // n) * (h + 20); s.paste(im.resize((w, h)), (X, Y)); q.text((X + 3, Y + h + 4), str(ts[i]), fill='black'); os.remove(f'{b}_{ts[i]}.jpg')
    s.save(out, quality=88)


if __name__ == '__main__':
    d, c, a = sys.argv[1].rstrip('/'), sys.argv[2], sys.argv[3:]
    if c == 'monta': monta(d)
    elif c == 'pubblica': pubblica(d, *a)
    elif c == 'controlla': sys.exit(controlla(d, float(a[0]) if a else .1))
    elif c == 'guarda': guarda(d, a[0], a[1:])
