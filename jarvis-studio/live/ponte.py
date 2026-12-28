#!/usr/bin/env python3
"""Jarvis in diretta: the same Jarvis page, fed straight from the files on this computer.

    ponte.py prepara <sorgenti> <id> [nome]   copy a motion design project in <BASE>/<id> (fonts linked from the system)
    ponte.py avvia [id]                       serve http://localhost:8787 and push every save and every rendered frame

BASE = $JARVIS_VIVO or ~/JarvisMotore/vivo. Each save of scene/*.js or comune.js reaches the page in about 0.1 s and is kept as a
version (storia/). diretta.json {"nota","chi"} says what is being done; render.js writes render/NNNNN.jpg and render.json.
Only this computer can open it (127.0.0.1, Host and Origin checked); files are read only from BASE; it never runs commands.
"""
import glob, json, mimetypes, os, queue, re, shutil, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', 'scena'))
import scena  # noqa: E402
BASE = os.path.realpath(os.environ.get('JARVIS_VIVO') or os.path.expanduser('~/JarvisMotore/vivo'))
PORTA = int(os.environ.get('JARVIS_PORTA') or 8787)
SCRIVE = ('notes', 'todo', 'commands', 'edits', 'versions', 'diag')   # what the page itself may save
ORA = lambda: int(time.time() * 1000)
rj = lambda p, d=None: json.load(open(p, encoding='utf8')) if os.path.exists(p) else d


def wj(p, o):
    with open(p + '.tmp', 'w', encoding='utf8') as f: json.dump(o, f, ensure_ascii=False)
    os.replace(p + '.tmp', p)


class Stato:
    def __init__(self):
        self.lk = threading.RLock(); self.docs = rj(os.path.join(BASE, 'dati.json'), {}); self.cl = set()

    def put(self, p, d, save=False):
        with self.lk:
            if d is None: self.docs.pop(p, None)
            elif self.docs.get(p) == d: return
            else: self.docs[p] = d
            m = json.dumps({'p': p, 'd': d}, ensure_ascii=False)
            for q in self.cl: q.put(m)
            if save: wj(os.path.join(BASE, 'dati.json'), {k: v for k, v in self.docs.items() if k.split('/')[0] in SCRIVE})

    def apri(self):
        with self.lk:
            q = queue.Queue(); q.put(json.dumps({'tutto': self.docs}, ensure_ascii=False)); self.cl.add(q); return q


ST = Stato()


class Vivo:
    """One project folder turned into the documents the page reads."""
    def __init__(self, pid):
        self.pid, self.d = pid, os.path.join(BASE, pid); self.sig = {}; self.log = []; self.rn = -1; self.t0 = time.time()
        os.makedirs(self.d + '/storia', exist_ok=True); H = rj(self.d + '/storia/lista.json', {'id': pid, 'list': []}); self.H = H
        self.rev = max([h['rev'] for h in H['list']] + [0]); self.code = {}; self.comune = None
        v = rj(f'{self.d}/storia/{self.rev}.json')
        if v: self.code = {s['f']: s['code'] for s in v['scena']['scene']}; self.comune = v['scena']['comune']

    def dico(self, a, m, lv='info'):
        self.log = [{'t': time.strftime('%H:%M:%S'), 'a': a, 'who': {'faceless': 'MOTION', 'montaggio': 'MONTAGGIO'}.get(a, 'JARVIS'), 'm': m, 'lv': lv}] + self.log[:59]
        ST.put('live/log', {'entries': self.log})

    def file(self):
        r = {}
        for f in glob.glob(self.d + '/scene/*.js') + [self.d + '/' + n for n in ('comune.js', 'dati.js', 'progetto.json', 'diretta.json', 'clip/vivo.mp4')]:
            try: s = os.stat(f); r[os.path.relpath(f, self.d)] = (s.st_mtime_ns, s.st_size)
            except OSError: pass
        return r

    def lavoro(self, stato, msg, pct, eta=None, agente='faceless', passo='Animazioni'):
        P = self.P; ora = {'agent': agente, 'who': 'JARVIS', 'msg': msg, 'tc': None}
        ST.put('live/job', {'v': 2, 'id': self.pid, 'title': P['nome'], 'style': 'motion', 'styleName': 'in diretta dal Mac', 'color': P.get('colore', '#E3122B'), 'mode': '4K', 'dur': P['dur'],
            'status': stato, 'progress': pct, 'steps': [{'id': 'render' if agente == 'montaggio' else 'captions', 'name': passo, 'agent': agente, 'state': 'work' if stato == 'working' else 'done', 'secs': None}],
            'src': '', 'now': ora, 'output': {}, 'eta': eta, 'etaAt': ORA() if eta is not None else None})
        ST.put('live/agents', {'map': {agente: {'status': 'work' if stato == 'working' else 'done', 'task': msg}}})

    def scene(self, focus):
        P, S = scena.carica(self.d); self.P = P; D = rj(self.d + '/diretta.json', {}) or {}; u = lambda f: f'/_blob/{self.pid}/{f}' if f else None
        ts = []
        for s in S:
            m = re.search(r'\bt\s*:\s*([\d.]+)', s['code'])
            if m: ts.append((float(m.group(1)), s))
        ts.sort(key=lambda q: q[0]); comune = scena.rd(self.d + '/comune.js'); L = []; h = None
        for i, (t, s) in enumerate(ts):
            f, new = s['file'], s['code']; old = self.code.get(f); n = re.search(r"\bnome\s*:\s*'((?:[^'\\]|\\.)*)'", new); fi = re.search(r'\bfine\s*:\s*([\d.]+)', new)
            end = ts[i + 1][0] if i + 1 < len(ts) else float(fi.group(1)) if fi else P['dur']; O = set((old or '').split('\n')); R = new.split('\n')
            q = {'f': f, 'n': n.group(1).replace("\\'", "'") if n else f, 't': t, 'end': end, 'st': 'sto scrivendo' if f == focus else 'fatta', 'code': new, 'righe': [k for k, r in enumerate(R) if r not in O][:300] if f == focus else []}
            L.append(q)
            if f == focus:
                h = {'f': f, 'n': q['n'], 't': t, 'fine': end, 'piu': len(q['righe']), 'meno': sum(r not in set(R) for r in O) if old else 0,
                     'diff': scena.diff(old, new) if old is not None else [['', new[:1500]]]}
        if not h and focus and L:   # shared tools changed
            q = L[0]; h = {'f': q['f'], 'n': 'Strumenti comuni', 't': q['t'], 'fine': q['end'], 'piu': 0, 'meno': 0, 'diff': scena.diff(self.comune, comune)}
        self.code = {q['f']: q['code'] for q in L}; self.comune = comune
        base = {'id': self.pid, 'W': P['W'], 'H': P['H'], 'fps': P['fps'], 'dur': P['dur'], 'motore': scena.rd(os.path.join(scena.QUI, 'motore.js')), 'dati': scena.rd(self.d + '/dati.js'),
                'img': {k: u(v['file']) for k, v in P['immagini'].items()}, 'font': {}, 'audio': u(P.get('audio')), 'clip': False, 'anton': ''}
        c = (P.get('clip') or {}).get('vivo')   # filmed footage: a light mp4 with the picture on the left, the cut-out on the right and the sound
        if c and os.path.exists(f'{self.d}/{c}'): base['clip'] = True; base['audio'] = f"{u(c)}?{int(os.path.getmtime(f'{self.d}/{c}'))}"
        if focus: self.rev += 1
        live = {'id': self.pid, 'rev': self.rev, 'at': ORA(), 'comune': comune, 'scene': L, 'focus': [h['t'], h['fine']] if h else None, 'chi': h['f'] if h else '', 'fuori': []}
        if h:
            h.update(rev=self.rev, at=live['at'], nota=D.get('nota') or 'Codice salvato'); self.H['list'] = (self.H['list'] + [h])[-60:]
            wj(f'{self.d}/storia/{self.rev}.json', {'base': base, 'scena': live}); wj(self.d + '/storia/lista.json', self.H)
        ST.put('live/timeline', {'dur': P['dur'], 'fps': P['fps'], 'tracks': [{'name': 'Video', 'color': '#7C8794', 'clips': [[q['t'], q['end'], q['n'], 'camera'] for q in L]}] + (P.get('tracce') or []), 'wave': P.get('onda') or [], 'code': []})
        if P.get('parole'): ST.put('live/transcript', {'dur': P['dur'], 'words': P['parole']})
        ST.put('live/plan', {'ready': False, 'proxy': base['audio']}); ST.put('scena/base', base); ST.put('live/scene', live); ST.put('live/storia', dict(self.H))
        if h: self.dico('faceless', f"{h['n']} · {h['nota']} (+{h['piu']} −{h['meno']} righe)")

    def render(self):
        R = rj(self.d + '/render.json')
        if not R: return
        n = self.rn if self.rk == R['t0'] else -1; self.rk = R['t0']; a = n
        while n + 1 < R['tot'] and os.path.exists(f"{self.d}/render/{n + 1:05d}.jpg"): n += 1
        if n == a and not (R.get('fine') and self.rf != R['t0']): return
        self.rn = n; tot = R['tot']; m = f'Render 4K · fotogramma {n + 1} di {tot}'
        if R.get('fine'):
            self.rf = R['t0']; ST.put('live/preview', {'frames': [], 'video': f"/_blob/{self.pid}/{R['fine']}?{R['t0']}", 'live': None}); self.lavoro('done', 'Video pronto', 100, 0, 'montaggio', 'Render 4K')
            self.dico('montaggio', f'Video pronto: {tot} fotogrammi in {R.get("sec", 0)} s', 'ok'); return
        if n < 0: return
        v = (n + 1) / max(.1, time.time() - R['t0']); self.lavoro('working', m, round(100 * (n + 1) / tot), round((tot - n - 1) / v), 'montaggio', 'Render 4K')
        ST.put('live/preview', {'frames': [], 'video': None, 'live': {'src': f"/_blob/{self.pid}/render/{n:05d}.jpg?{R['t0']}", 't': n / R['fps'], 'diretta': True, 'n': n + 1, 'tot': tot}})
        if a < 0:
            self.dico('montaggio', f'Render 4K partito: {tot} fotogrammi'); l = ST.docs.get('live/scene')
            if l: ST.put('live/scene', dict(l, chi='', scene=[dict(x, st='fatta') for x in l['scene']]))

    rk = rf = None

    def gira(self):
        self.P = rj(self.d + '/progetto.json'); primo = True
        while True:
            try:
                s = self.file(); mut = [f for f in s if self.sig.get(f) != s[f]] + [f for f in self.sig if f not in s]
                if mut:
                    time.sleep(.03); s = self.file(); self.sig = s
                    fo = [f for f in mut if f.startswith('scene/')]; vero = [] if not self.code else [f for f in fo if self.code.get(os.path.basename(f)) != scena.rd(self.d + '/' + f).strip().rstrip(';')]
                    com = self.comune is not None and 'comune.js' in mut and self.comune != scena.rd(self.d + '/comune.js')
                    if primo or vero or com or set(mut) - {'diretta.json'} - set(fo) - {'comune.js'}:
                        self.scene(os.path.basename(max(vero, key=lambda f: s.get(f, (0,))[0])) if vero else 'comune.js' if com else None)
                        if vero or com or primo: ST.put('live/preview', {'frames': [], 'video': None, 'live': None})
                    D = rj(self.d + '/diretta.json', {}) or {}
                    self.lavoro('working' if D.get('al_lavoro', True) else 'done', D.get('nota') or 'Scrivo le animazioni', D.get('pct', 0))
                    primo = False
                self.render()
            except Exception as e: print('vivo:', type(e).__name__, e, flush=True); time.sleep(.3)
            time.sleep(.05 if self.rn >= 0 else .1)


class Web(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def mio(self, scrive=False):
        ok = (f'localhost:{PORTA}', f'127.0.0.1:{PORTA}'); h = self.headers.get('Host', ''); o = self.headers.get('Origin')
        return h in ok and (o in ['http://' + k for k in ok] if scrive else o in [None] + ['http://' + k for k in ok])

    def out(self, code, body=b'', ct='application/json', **h):
        self.send_response(code); self.send_header('Content-Type', ct); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store')
        for k, v in h.items(): self.send_header(k.replace('_', '-'), v)
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if not self.mio(): return self.out(403)
        p = unquote(urlsplit(self.path).path)
        if p == '/':
            j = scena.rd(os.path.join(QUI, '..', 'v6', 'jarvis.html'))
            return self.out(200, ('<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><script>' + scena.rd(QUI + '/ponte.js') + '</script></head><body>' + j + '</body></html>').encode(), 'text/html; charset=utf-8')
        if p == '/eventi':
            self.send_response(200); self.send_header('Content-Type', 'text/event-stream'); self.send_header('Cache-Control', 'no-store'); self.send_header('Connection', 'close'); self.end_headers(); q = ST.apri(); self.close_connection = True
            try:
                while True:
                    try: m = 'data: ' + q.get(timeout=10) + '\n\n'
                    except queue.Empty: m = ': ci sono\n\n'
                    self.wfile.write(m.encode()); self.wfile.flush()
            except OSError: pass
            finally: ST.cl.discard(q)
            return
        m = re.fullmatch(r'/doc/storia/([a-z0-9-]+)-(\d+)', p)
        if m:
            o = rj(f'{BASE}/{m[1]}/storia/{m[2]}.json'); return self.out(200 if o else 404, json.dumps(o, ensure_ascii=False).encode())
        if p.startswith('/_blob/'):
            f = os.path.realpath(os.path.join(BASE, p[7:]))
            if not f.startswith(BASE + os.sep) or not os.path.isfile(f): return self.out(404)
            n = os.path.getsize(f); a, b = 0, n - 1; r = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers.get('Range', ''))
            if r and (r[1] or r[2]):
                a, b = (int(r[1]), min(int(r[2] or b), b)) if r[1] else (max(0, n - int(r[2])), b)
                if a > b: return self.out(416)
            with open(f, 'rb') as h: h.seek(a); d = h.read(b - a + 1)
            x = {'Accept_Ranges': 'bytes'}
            if r: x['Content_Range'] = f'bytes {a}-{b}/{n}'
            return self.out(206 if r else 200, d, mimetypes.guess_type(f)[0] or 'application/octet-stream', **x)
        self.out(404)

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); p = unquote(self.path)
        if not self.mio(True) or n > 400000: self.close_connection = True; return self.out(403)
        d = json.loads(self.rfile.read(n) or b'null'); m = re.fullmatch(r'/doc/([a-z]+)/([\w-]{1,80})', p)
        if not m or m[1] not in SCRIVE: return self.out(403)
        ST.put(p[5:], d, True); self.out(200, b'{}')


class Server(ThreadingHTTPServer):
    def handle_error(self, *a): pass   # a closed browser tab is not an error


def prepara(src, pid, nome=None):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,60}', pid): sys.exit('id non valido')
    src = os.path.abspath(src); d = os.path.join(BASE, pid)
    if os.path.exists(d): sys.exit(d + ' esiste già')
    shutil.copytree(src, d, ignore=shutil.ignore_patterns('fonts', 'index.html', '*.py', '*.sh', 'guida*', 'v1_*', 'strumenti')); P = rj(d + '/progetto.json'); P['id'] = pid; P['nome'] = nome or P['nome']
    for k, v in P['font'].items():
        q = [f'{c}/{os.path.basename(v["file"])}' for c in ('/Library/Fonts', os.path.expanduser('~/Library/Fonts'), src + '/fonts')]; v['file'] = next((f for f in q if os.path.exists(f)), v['file'])
    P.pop('clip', None); wj(d + '/progetto.json', P); print(d)


if __name__ == '__main__':
    os.makedirs(BASE, exist_ok=True); a = sys.argv[1:]
    if a[:1] == ['prepara']: prepara(*a[1:]); sys.exit()
    L = sorted(glob.glob(BASE + '/*/progetto.json'), key=lambda f: max(os.path.getmtime(q) for q in glob.glob(os.path.dirname(f) + '/scene/*') + [f]))
    pid = a[1] if len(a) > 1 else os.path.basename(os.path.dirname(L[-1])) if L else sys.exit('nessun progetto in ' + BASE)
    threading.Thread(target=Vivo(pid).gira, daemon=True).start(); s = Server(('127.0.0.1', PORTA), Web); s.daemon_threads = True
    print(f'Jarvis in diretta: http://localhost:{PORTA}/#editor · {pid}', flush=True); s.serve_forever()
