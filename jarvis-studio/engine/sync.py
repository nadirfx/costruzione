#!/usr/bin/env python3
"""Turn a project's state.json into the documents Jarvis reads live (collection "live" + "projects").

Usage: python3 sync.py <project-id> [out_dir]
Writes one JSON file per document into out_dir (default engine/work/sync/<id>/):
  live__job.json, live__agents.json, live__log.json, live__transcript.json,
  live__timeline.json, live__checks.json, live__preview.json, projects__<id>.json
Claude sends them with ArtifactData "batch" (set, pinned with if_version).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE_NAMES = {'studio-verde': 'Studio verde', 'titolo-elegante': 'Titolo elegante', 'hormozi': 'Hormozi', 'neon-titoli': 'Neon titoli', 'filo-rosso': 'Filo rosso'}
SN = {'wait': 'idle', 'work': 'working', 'done': 'done', 'fail': 'error'}
STATUS = {'al lavoro': 'working', 'pronto': 'done', 'da correggere': 'done', 'errore': 'error'}


def eta(st):
    """Real time left, from the render's own progress (frames done / elapsed) and the measured share of each phase:
    the text layer takes about 2.1x the time of joining the video (435 s vs ~200 s on the 7 s lesson)."""
    import time as _t
    out = {'etaAt': int(_t.time() * 1000)}
    if STATUS.get(st['project']['status'], 'working') != 'working':
        out['eta'] = 0
        return out
    rp = st.get('rp') or {}
    cur = next((x for x in st['steps'] if x.get('state') == 'work'), None)
    rest_after = 12.0   # checks + export, measured ~10 s
    if cur and cur['id'] == 'render' and rp.get('n'):
        frac = max(0.0, min(1.0, rp['k'] / rp['n']))
        el = max(0.1, _t.time() - rp.get('t0', _t.time()))
        if frac > 0.03:
            phase_total = el / frac
            left = phase_total - el
            if rp.get('ph') == 'scritte':
                left += phase_total * 0.47
            out['eta'] = round(left + rest_after)
            out['rp'] = {'ph': rp.get('ph'), 'k': rp['k'], 'n': rp['n']}
    elif cur and cur['id'] in ('checks', 'export'):
        out['eta'] = round(rest_after)
    return out


def build(pid):
    st = json.load(open(os.path.join(HERE, '..', 'projects', pid, 'state.json')))
    p = st['project']
    docs = {}
    docs['live/job'] = {
        'v': 2, 'id': pid, 'title': p['name'], 'style': p['style'], 'styleName': STYLE_NAMES.get(p['style'], p['style']),
        'color': p['color'], 'mode': p.get('mode'), 'dur': p.get('dur'), 'status': STATUS.get(p['status'], 'working'),
        'progress': p.get('progress', 0), 'steps': st['steps'], 'src': p.get('src'), 'now': st.get('now') or {}, 'output': st.get('output') or {},
    }
    docs['live/job'].update(eta(st))
    docs['live/agents'] = {'map': {a: {'status': SN.get(v['state'], 'idle'), 'task': v['doing']} for a, v in st['agents'].items()}}
    docs['live/log'] = {'entries': [{'t': e['t'], 'a': e['agent'], 'who': e['who'], 'm': e['msg'], 'lv': e.get('level', 'info'),
                                     **({'tc': e['tc']} if 'tc' in e else {})} for e in st['log'][:60]]}
    tr = st.get('transcript') or {}
    docs['live/transcript'] = {'dur': tr.get('dur', 0), 'words': [list(w) for w in tr.get('words', [])][:1500]}
    tl = st.get('timeline') or {}
    docs['live/timeline'] = {'dur': tl.get('dur', 0), 'fps': 60 if p.get('mode') == '4K' else 30,
                             'tracks': enrich(pid, tl.get('tracks', []), p), 'wave': wave(pid, tl.get('dur', 0)), 'code': code(pid, st)}
    docs['live/checks'] = {'items': [{'n': c['name'], 'v': c['val'], 'goal': c['goal'], 'st': c.get('state', 'ok' if c['ok'] else 'fail')}
                                     for c in st.get('checks', [])]}
    docs['live/plan'] = plan_doc(pid)
    docs['live/preview'] = {'frames': [{'t': f['t'], 'label': f['label'], 'src': f['src']} for f in st.get('previews', [])[:6] if f.get('src')],
                            'video': st.get('video_url'), 'live': _live(pid, st)}
    ok = sum(1 for c in st.get('checks', []) if c.get('state', 'ok') != 'fail')
    out = st.get('output') or {}
    docs[f'projects/{pid}'] = {'name': p['name'], 'style': p['style'], 'color': p['color'], 'status': p['status'],
                               'statusLabel': p['status'] + (f" · controlli {ok}/{len(st['checks'])}" if st.get('checks') else ''),
                               'date': p['created'].replace('T', ' ')[:16], 'path': out.get('path'), 'mb': out.get('mb'),
                               'dur': p.get('dur'), 'kind': p.get('kind') or 'Lezione · ' + STYLE_NAMES.get(p['style'], p['style']), 'live': True,
                               'vertical': (p.get('h') or 0) > (p.get('w') or 0)}
    pv0 = next((f.get('src') for f in st.get('previews', []) if f.get('src')), None)
    if pv0:
        docs[f'projects/{pid}']['thumb'] = pv0
    mf = os.path.join(HERE, 'work', pid, 'media.json')
    if os.path.exists(mf):
        mj = json.load(open(mf))
        if mj.get('proxy'):
            docs[f'projects/{pid}']['preview'] = mj['proxy']
    return docs


def _plan(pid):
    for f in (os.path.join(HERE, '..', 'projects', pid, 'plan.json'), os.path.join(HERE, 'work', pid, 'plan.json')):
        if os.path.exists(f):
            return json.load(open(f))
    return None


def _n(v):
    return str(round(v, 2)).replace('.', ',')


def enrich(pid, tracks, p):
    """Add keyframes and effect properties (as in an After Effects / Premiere effect panel) to each clip."""
    P = _plan(pid)
    els = P['els'] if P else []
    out = []
    for t in tracks:
        clips = []
        for c in t['clips']:
            a, b, lab, ag = c[:4]
            keys, props = [], {}
            if t['name'] == 'Video':
                keys = [a, b]
                props = {'Zoom': '1,30× → 1,38× (+8% sulle parole chiave)', 'Ancora': 'volto', 'Movimento': 'spinta lenta'}
            elif t['name'] == 'Voce':
                props = {'Loudness': '−14 LUFS', 'Picco': '≤ −1,5 dB', 'Musica': 'nessuna (la metti tu)'}
            else:
                e = next((e for e in els if (e['kind'] == 'line' and e['text'] == lab and abs(e['chars'][0] - a) < .05)
                          or (e['kind'] == 'cap' and e.get('text') == lab and abs(e['a'] - a) < .05)
                          or (e['kind'] == 'kw' and abs(e['a'] - a) < .05)), None)
                if e and e['kind'] == 'line' and t['name'] == 'Scritte':
                    keys = [e['chars'][0], e['chars'][-1], e['dim'], e['fade'][0], e['fade'][1]]
                    props = {'Font': 'SF Pro Display Semibold', 'Dimensione': f"{_n(e['size'])} px", 'Posizione': f"{round(e['x'])}, {round(e['y'])}",
                             'Scrittura': '20 lettere/s sulla voce', 'Bagliore esterno': 'bianco · 95 + 50 px', 'Opacità': '100 → 55 → 0 %',
                             'Scorrimento': f"{e['drift'][0]:+.0f} px/s"}
                elif e and e['kind'] == 'cap':
                    keys = [e['a'], e['a'] + .1, e['b']]
                    props = {'Font': e.get('font', ''), 'Dimensione': f"{_n(e['size'])} px", 'Posizione': f"{round(e['x'])}, {round(e['y'])}",
                             'Entrata': 'scatto 0,1 s' if e.get('pop') else 'dissolvenza', 'Righe': ' / '.join(l['t'] for l in e['lines'])}
                elif e and e['kind'] == 'kw':
                    fs = e['fade']
                    if t['name'] == 'Parole chiave':
                        keys = [e['a'], e['sh'], fs[0], fs[1]]
                        props = {'Font': {'IK': 'SF Pro Display Black Italic', 'NY': 'New York Black Italic', 'SFB': 'SF Pro Display Black'}.get(e.get('font', 'IK'), e.get('font')),
                                 'Dimensione': f"{_n(e['size'])} px", 'Colore': e['color'], 'Posizione': f"{round(e['x'])}, {round(e['y'])}",
                                 'Sfocatura': '26 → 0 px' if e.get('entry', 'blur') == 'blur' else '—',
                                 'Bagliore esterno': f"{e['color']} · 58 / 26 / 9 px", 'Scorrimento': f"+{e.get('slide', 0)} px →" if e.get('slide') else '—',
                                 'Light sweep': 'sì' if e.get('sweep') else 'no (solo su richiesta)'}
                    elif t['name'] == 'Camera':
                        keys = [e['a'], e['a'] + .38, fs[0], min(b, fs[0] + .25)]
                        props = {'Scala': '+8 % in 0,38 s', 'Ritorno': '0,25 s', 'Curva': 'ease-out / ease-in-out'}
                    elif t['name'] == 'Effetti':
                        keys = [e['a'], e['sh']]
                        props = {'Effetto': lab, 'Durata': f"{_n(e['sh'] - e['a'])} s"}
            clips.append([a, b, lab, ag, [round(k, 3) for k in keys if a - 1e-3 <= k <= b + 1e-3], props])
        out.append({**t, 'clips': clips})
    return out


FONTS = {'IK': 'SF Pro Display Black Italic', 'IS': 'SF Pro Display Semibold', 'SFH': 'SF Pro Display Heavy Italic',
         'SFB': 'SF Pro Display Black', 'SFX': 'SF Pro Display Heavy', 'NY': 'New York Black Italic'}


def code(pid, st):
    """The edit as code: one line per element, taken from the real plan the renderer draws (plan.json)."""
    P = _plan(pid)
    lines = []
    p = st['project']
    lines.append({'t': 0, 'a': 'jarvis', 'op': 'progetto', 'c': {'id': pid, 'stile': p['style'], 'colore': p['color'], 'formato': f"{p.get('w', '?')}x{p.get('h', '?')}", 'fps': 60 if p.get('mode') == '4K' else 30}})
    for i, c in enumerate(((st.get('timeline') or {}).get('tracks') or [{}])[0].get('clips', [])):
        lines.append({'t': c[0], 'a': 'camera', 'op': 'inquadratura', 'c': {'n': i + 1, 'da': c[0], 'a': c[1], 'zoom': '1.30>1.38', 'ancora': 'volto'}})
    for e in (P['els'] if P else []):
        if e['kind'] == 'line':
            lines.append({'t': e['chars'][0], 'a': 'grafico', 'op': 'scritta', 'c': {'testo': e['text'], 'font': FONTS['IS'], 'size': e['size'], 'x': round(e['x']), 'y': round(e['y']),
                          'scrittura': [e['chars'][0], e['chars'][-1]], 'grigio': e['dim'], 'esce': e['fade'], 'bagliore': 'bianco 95/50', 'drift': e['drift']}})
        elif e['kind'] == 'cap':
            lines.append({'t': e['a'], 'a': 'grafico', 'op': 'didascalia', 'c': {'righe': [l['t'] for l in e['lines']], 'colori': [l['c'] for l in e['lines']], 'font': FONTS.get(e['font'], e['font']),
                          'size': e['size'], 'x': round(e['x']), 'y': round(e['y']), 'entra': e['a'], 'esce': e['b'], 'scatto': e.get('pop', False)}})
        else:
            lines.append({'t': e['a'], 'a': 'grafico', 'op': 'parola_chiave', 'c': {'testo': ' '.join(e['lines']), 'font': FONTS.get(e.get('font', 'IK'), e.get('font')), 'size': e['size'],
                          'colore': e['color'], 'x': round(e['x']), 'y': round(e['y']), 'entra': e['a'], 'nitida': e['sh'], 'esce': e['fade'],
                          'effetto': e.get('entry', 'blur'), 'bagliore': [58, 26, 9], 'scorre': e.get('slide', 0), 'sweep': bool(e.get('sweep'))}})
            lines.append({'t': e['a'], 'a': 'camera', 'op': 'zoom', 'c': {'scala': '+8%', 'in': [e['a'], round(e['a'] + .38, 3)], 'out': [e['fade'][0], round(e['fade'][0] + .25, 3)], 'curva': 'easeOut/easeInOut'}})
    if st.get('checks') or any(s_['id'] == 'audio' and s_['state'] == 'done' for s_ in st['steps']):
        lines.append({'t': 0, 'a': 'mixer', 'op': 'audio', 'c': {'loudness': -14, 'picco': -1.5, 'musica': None, 'sfx': None}})
    def r3(v):
        if isinstance(v, float):
            return round(v, 3)
        if isinstance(v, list):
            return [r3(x) for x in v]
        if isinstance(v, dict):
            return {k: r3(x) for k, x in v.items()}
        return v
    lines = [r3(l) for l in lines]
    lines.sort(key=lambda l: (l['t'], l['op'] != 'inquadratura'))
    return lines[:400]


def _live(pid, st):
    """Latest frame of the edit uploaded while rendering (Claude writes work/<id>/live_src.json after each upload)."""
    f = os.path.join(HERE, 'work', pid, 'live_src.json')
    if st['project'].get('status') != 'al lavoro' or not os.path.exists(f):
        return None
    return json.load(open(f))


def plan_doc(pid):
    """What the editor needs to play the edit live: the plan the renderer draws, the camera curve, proxy and filmstrip."""
    wd = os.path.join(HERE, 'work', pid)
    out = {'ready': False}
    P = _plan(pid)
    if P:
        els = []
        for e in P['els']:
            e = dict(e)
            for k in ('words',):
                e.pop(k, None)
            els.append(e)
        out.update(ready=True, W=P['W'], H=P['H'], glowWhite=P['glowWhite'], els=els)
        if P.get('cam_style'):
            out['camStyle'] = P['cam_style']
        if P.get('cutk'):
            out['cutk'] = P['cutk']
        if P.get('cam_sides'):
            out['camSides'] = P['cam_sides']
    cf = os.path.join(wd, 'cam.json')
    if os.path.exists(cf):
        c = json.load(open(cf))
        out['camFps'] = c['fps'] / 2
        out['cam'] = [[round(v, 4) for v in x] for x in c['cam']]
    mf = os.path.join(wd, 'media.json')   # written by Claude after uploading proxy.mp4 / strip.jpg as assets
    if os.path.exists(mf):
        out.update(json.load(open(mf)))
    shf = os.path.join(wd, 'shots.json')
    if os.path.exists(shf):
        out['shots'] = [{'t0': round(x['t0'], 3), 't1': round(x['t1'], 3), 'face': [round(v, 4) for v in x['face']] if x.get('face') else None} for x in json.load(open(shf))]
    sf = os.path.join(wd, 'strip.json')
    if os.path.exists(sf):
        out['strip'] = json.load(open(sf))
    return out


def wave(pid, dur):
    import subprocess, numpy as np
    src = next((f for f in (os.path.join(HERE, 'work', pid, 'audio.wav'), os.path.join(HERE, 'work', pid, 'voice16.wav')) if os.path.exists(f)), None)
    if not src or not dur:
        return []
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    n = int(min(600, max(50, dur * 40)))
    if len(a) < n:
        return []
    r = np.sqrt((a[:len(a) // n * n].reshape(n, -1) ** 2).mean(1))
    r = r / (r.max() + 1e-9)
    return [round(float(v), 2) for v in r]


if __name__ == '__main__':
    pid = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'work', 'sync', pid)
    os.makedirs(out, exist_ok=True)
    docs = build(pid)
    total = 0
    for k, v in docs.items():
        fn = os.path.join(out, k.replace('/', '__') + '.json')
        json.dump(v, open(fn, 'w'), ensure_ascii=False)
        total += os.path.getsize(fn)
        print(fn, os.path.getsize(fn))
    print('totale', total)
    # links the app needs: say it loudly instead of publishing an editor without preview
    miss = [n for n, ok in (('proxy', (docs.get('live/plan') or {}).get('proxy')), ('pellicola', (docs.get('live/plan') or {}).get('strip')),
                            ('riferimento A/B', (docs.get('live/plan') or {}).get('ref')), ('fotogrammi chiave', docs['live/preview']['frames']),
                            ('video finale', docs['live/preview']['video'])) if not ok]
    if miss:
        print('ATTENZIONE, mancano i collegamenti a:', ', '.join(miss))
