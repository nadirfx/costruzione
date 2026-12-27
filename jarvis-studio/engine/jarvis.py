#!/usr/bin/env python3
"""Jarvis — motore di montaggio automatico (stile Studio verde).

Uso:
  python3 jarvis.py run --video IN.mp4 --project lezione-03 --keywords "abilità,super ricercata,opportunità"
                        [--color #00FE38] [--sweep] [--preview] [--name "Lezione 03"] [--fix "abilita=abilità"]

Ogni passo scrive lo stato completo in projects/<id>/state.json (letto da Jarvis dal vivo)
e una riga in projects/<id>/events.jsonl. Le regole vengono da CLAUDE.md e stili/studio-verde/STILE.md.
"""
import argparse, json, math, os, re, subprocess, sys, time, shutil, base64, unicodedata
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
PROJECTS = os.path.join(HERE, '..', 'projects')
WORK = os.path.join(HERE, 'work')
LIVE_EVERY = int(os.environ.get('JARVIS_LIVE_EVERY') or 60)   # frames between two live updates (the Mac app uses 6)

# ---- measured style values (stili/studio-verde/STILE.md) ----
STYLE = {
    'line_size': 76,          # px at 1080p (from the measured widths: 73–80 px)
    'line_gap': 62,           # px between line tops (compact stack)
    'type_cps': 20,           # letters per second
    'glow_white': [[95, .8], [50, .25]],
    'kw_max': 162, 'kw_max_multi': 128, 'kw_min': 85,
    'kw_sharp': 0.32,         # blur -> sharp
    'punch': 0.08, 'punch_in': 0.38, 'punch_out': 0.25,
    'slide': 80,              # keywords slide left -> right
    'base_zoom': 1.30, 'base_zoom_v': 1.08, 'push': 0.08,   # camera starts pushed in (measured 1.31x in the approved render)
    'min_block': 0.8, 'per_word': 0.3, 'sync_tol': 0.05,
}

# camera of the user's After Effects render (measured 22-23 Dec 2026 on Composizione 1 and the WhatsApp export):
# one long push 1.322x -> 1.607x starting 0.35 s into the shot, ease-out over 2.95 s, with the picture sliding 11.6 % of
# the width away from the texts; same zoom held through the next shot; final wide shot opens 1.199x -> 1.052x in 0.6 s.
AE = {'z0': 1.322, 'z1': 1.607, 'start': 0.35, 'dur': 2.95, 'pan': 0.116, 'z_end': 1.052, 'z_amp': 0.147}

AGENTS = [
    ('jarvis', 'JARVIS', 'direzione', 1),
    ('regista', 'Regista', 'regia', 2), ('montaggio', 'Capo montaggio', 'montaggio', 2),
    ('audio', 'Capo audio', 'audio', 2), ('controllo', 'Controllo qualità', 'controllo', 2),
    ('analista', 'Analista riferimenti', 'regia', 3), ('sceneggiatore', 'Sceneggiatore', 'regia', 3),
    ('trascrittore', 'Trascrittore', 'montaggio', 3), ('tagliatore', 'Tagliatore', 'montaggio', 3),
    ('camera', 'Operatore camera', 'montaggio', 3), ('grafico', 'Grafico', 'montaggio', 3),
    ('faceless', 'Animatore faceless', 'montaggio', 3), ('broll', 'B-roll', 'montaggio', 3),
    ('sound', 'Sound designer', 'audio', 3), ('mixer', 'Mixer', 'audio', 3),
    ('ctl_sync', 'Sincronizzazione', 'controllo', 3), ('ctl_safe', 'Safe zone e movimento', 'controllo', 3),
    ('ctl_audio', 'Controllo audio', 'controllo', 3),
]
STEPS = [
    ('ingest', 'Ricevo il video', 'jarvis'), ('transcribe', 'Trascrizione', 'trascrittore'),
    ('shots', 'Inquadrature e volto', 'camera'), ('direct', 'Regia e parole chiave', 'regista'),
    ('layout', 'Scritte', 'grafico'), ('camera', 'Camera e zoom', 'camera'),
    ('audio', 'Audio −14 LUFS', 'mixer'), ('render', 'Render', 'montaggio'),
    ('checks', 'Controlli', 'controllo'), ('export', 'Esportazione', 'jarvis'),
]


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"comando fallito: {' '.join(cmd[:3])}…\n{r.stderr[-1500:]}")
    return r.stdout


class State:
    def __init__(self, pid, name, args):
        self.dir = os.path.join(PROJECTS, pid)
        os.makedirs(self.dir, exist_ok=True)
        self.path = os.path.join(self.dir, 'state.json')
        self.ev = os.path.join(self.dir, 'events.jsonl')
        self.t0 = time.time()
        self.s = {
            'project': {'id': pid, 'name': name, 'style': args.style, 'color': args.color,
                        'sweep': bool(args.sweep), 'src': os.path.basename(args.video),
                        'created': time.strftime('%Y-%m-%dT%H:%M:%S'), 'status': 'al lavoro',
                        'progress': 0, 'mode': 'anteprima' if args.preview else '4K'},
            'agents': {a: {'name': n, 'dept': d, 'level': l, 'state': 'wait', 'doing': 'In attesa'} for a, n, d, l in AGENTS},
            'steps': [{'id': i, 'name': n, 'agent': a, 'state': 'wait', 'secs': None} for i, n, a in STEPS],
            'log': [], 'now': {}, 'transcript': {}, 'timeline': {}, 'checks': [], 'previews': [], 'output': {},
        }
        for a in ('sound', 'faceless', 'broll', 'analista'):
            self.s['agents'][a]['doing'] = 'Non serve in questo lavoro'
        self.save()

    def save(self):
        tmp = self.path + '.tmp'
        json.dump(self.s, open(tmp, 'w'), ensure_ascii=False)
        os.replace(tmp, self.path)

    def log(self, agent, msg, level='info', tc=None):
        e = {'t': time.strftime('%H:%M:%S'), 'who': self.s['agents'][agent]['name'], 'agent': agent, 'msg': msg, 'level': level}
        if tc is not None:
            e['tc'] = round(tc, 2)
        self.s['log'].insert(0, e)
        self.s['log'] = self.s['log'][:80]
        self.s['now'] = {'agent': agent, 'who': e['who'], 'msg': msg, 'tc': e.get('tc')}
        with open(self.ev, 'a') as f:
            f.write(json.dumps(e, ensure_ascii=False) + '\n')
        print(f"[{e['t']}] {e['who']}: {msg}", flush=True)
        self.save()

    def agent(self, a, state, doing):
        self.s['agents'][a].update(state=state, doing=doing)
        self.save()

    def step(self, sid, state, secs=None):
        for i, st in enumerate(self.s['steps']):
            if st['id'] == sid:
                st['state'] = state
                if state == 'work':
                    st['t0'] = round(time.time(), 1)   # start time, for the real "time left" in Jarvis
                if secs is not None:
                    st['secs'] = round(secs, 1)
                if state == 'done':
                    self.s['project']['progress'] = round(100 * (i + 1) / len(self.s['steps']))
        self.save()


def norm(w):
    w = unicodedata.normalize('NFC', w.lower())
    return re.sub(r"[^\w'àèéìòùáíóú]", '', w)


def fix_spelling(w, fixes):
    core = re.sub(r"[^\w'àèéìòù]", '', w)
    for a, b in fixes.items():
        if norm(core) == norm(a):
            return w.replace(core, b)
    # "abilita'" -> "abilità"
    return re.sub(r"([aeiou])'(?=\W|$)", lambda m: {'a': 'à', 'e': 'è', 'i': 'ì', 'o': 'ò', 'u': 'ù'}[m.group(1)], w)


# ------------------------------------------------------------------ steps
def check_fonts():
    need = [l.strip() for l in open(os.path.join(HERE, 'fonts.txt')) if l.strip() and not l.startswith('#')]
    miss = [n for n in need if not os.path.exists(os.path.join(HERE, 'fonts', n))]
    if miss:
        raise RuntimeError('Font mancanti in engine/fonts: ' + ', '.join(miss) + ' (vedi engine/fonts.txt).')


# Colours: everything is written as BT.709 and says so in the file. Without this ffmpeg converts RGB with the old SD
# matrix (BT.601) and players that assume BT.709 show the keyword green #00FE38 as 218 instead of 254.
BT709 = ['-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']


def step_ingest(S, args, wd):
    S.agent('jarvis', 'work', 'Leggo il video')
    check_fonts()
    info = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,duration,color_space:format=duration',
                          '-of', 'json', args.video]))
    v = [s for s in info['streams'] if s['codec_type'] == 'video'][0]
    has_a = any(s['codec_type'] == 'audio' for s in info['streams'])
    num, den = v['r_frame_rate'].split('/')
    meta = {'w': int(v['width']), 'h': int(v['height']), 'fps': float(num) / float(den),
            # the picture's own length: some ffprobe builds report a container up to 40 ms longer (2 extra frames)
            'dur': float(v.get('duration') or info['format']['duration']), 'audio': has_a,
            'matrix': v.get('color_space') or 'unknown'}
    if not has_a:
        raise RuntimeError('Il video non ha audio: serve la voce per sincronizzare le scritte.')
    shutil.copy(args.video, os.path.join(wd, 'src.mp4'))
    cuts = []
    if getattr(args, 'edits', ''):
        try:
            cuts = ((json.load(open(args.edits)).get('patches') or {}).get('__cuts') or {}).get('cuts') or []
        except (OSError, ValueError, AttributeError):
            cuts = []
    if cuts:
        meta = cut_source(S, wd, meta, cuts)
    S.s['project'].update(w=meta['w'], h=meta['h'], fps=round(meta['fps'], 3), dur=round(meta['dur'], 2))
    S.log('jarvis', f"Video ricevuto: {meta['w']}×{meta['h']}, {meta['fps']:.2f} fps, {meta['dur']:.1f} s. Piano in {len(STEPS)} passi.")
    return meta


def cut_source(S, wd, meta, cuts):
    """Remove the ranges cut in the editor (pauses, wrong takes) from the source, with 10 ms audio fades on every join
    so there are no clicks; the rest of the pipeline then runs on the shorter video (texts and camera re-timed)."""
    D = meta['dur']
    cs = sorted([max(0.0, float(a)), min(D, float(b))] for a, b in cuts if float(b) - float(a) >= 0.04)
    merged = []
    for a, b in cs:
        if merged and a <= merged[-1][1] + 0.02:
            merged[-1][1] = max(merged[-1][1], b)
        elif b > a:
            merged.append([a, b])
    keep, t = [], 0.0
    for a, b in merged:
        if a - t > 0.04:
            keep.append((t, a))
        t = b
    if D - t > 0.04:
        keep.append((t, D))
    if not merged or not keep:
        return meta
    src = os.path.join(wd, 'src.mp4'); full = os.path.join(wd, 'src_full.mp4'); shutil.move(src, full)
    fc, ins = [], ''
    for i, (a, b) in enumerate(keep):
        L = b - a
        fc.append(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0, L - 0.01):.4f}:d=0.01[a{i}]")
        ins += f'[v{i}][a{i}]'
    fc.append(f"{ins}concat=n={len(keep)}:v=1:a=1[v][a]")
    sh(['ffmpeg', '-v', 'error', '-y', '-i', full, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', src])
    cut_len = sum(b - a for a, b in merged)
    meta = dict(meta); meta['dur'] = round(sum(b - a for a, b in keep), 3)
    S.s['cuts'] = merged
    S.log('tagliatore', f'Tagliati {len(merged)} tratti ({cut_len:.1f} s) scelti nell\'editor: il video ora dura {meta["dur"]:.1f} s.')
    return meta


def step_transcribe(S, args, wd, meta):
    S.agent('trascrittore', 'work', 'Trascrivo parola per parola')
    wav = os.path.join(wd, 'voice16.wav')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'src.mp4'), '-ac', '1', '-ar', '16000', wav])
    from faster_whisper import WhisperModel
    m = WhisperModel('small', device='cpu', compute_type='int8')
    audio = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(audio, language=args.lang, word_timestamps=True, vad_filter=False, beam_size=5)
    fixes = dict(kv.split('=', 1) for kv in args.fix.split(',') if '=' in kv) if args.fix else {}
    words = []
    for sg in segs:
        for w in sg.words:
            t = fix_spelling(w.word.strip(), fixes)
            if t:
                words.append([round(w.start, 2), round(w.end, 2), t])
    if not words:
        raise RuntimeError('Nessuna parola trovata nella voce.')
    S.s['transcript'] = {'dur': meta['dur'], 'words': [[a, b, c, False] for a, b, c in words]}
    S.log('trascrittore', f'{len(words)} parole con i secondi ({words[0][0]:.2f}–{words[-1][1]:.2f} s).')
    return words


def detect_shots(wd, meta):
    w, h = 160, max(2, int(160 * meta['h'] / meta['w']) // 2 * 2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(wd, 'src.mp4'), '-vf', f'scale={w}:{h}',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.r_[0, np.abs(np.diff(f, axis=0)).mean((1, 2))]
    thr = max(18.0, np.median(d) * 6)
    cuts = [i for i in range(1, len(d)) if d[i] > thr and (i < 2 or d[i] > d[i - 1])]
    cuts = [c for k, c in enumerate(cuts) if k == 0 or c - cuts[k - 1] > meta['fps'] * 0.4]
    bounds = [0.0] + [c / meta['fps'] for c in cuts] + [meta['dur']]
    return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]


def detect_face(wd, meta, t0, t1):
    import cv2
    casc = [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in
            ('haarcascade_frontalface_default.xml', 'haarcascade_profileface.xml')]
    boxes = []
    for k in range(5):
        t = t0 + (t1 - t0) * (k + 0.5) / 5
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', os.path.join(wd, 'src.mp4'), '-frames:v', '1',
                              '-vf', 'scale=640:-2', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        hh = len(raw) // 640
        if hh < 10:
            continue
        g = np.frombuffer(raw[:640 * hh], np.uint8).reshape(hh, 640)
        best = None
        for ci, c in enumerate(casc):
            for img, flip in ((g, False), (g[:, ::-1].copy(), True)) if ci == 1 else ((g, False),):
                r = c.detectMultiScale(img, 1.1, 5, minSize=(40, 40))
                for (x, y, w, h) in r:
                    if flip:
                        x = 640 - x - w
                    if best is None or w * h > best[2] * best[3]:
                        best = (x, y, w, h)
            if best is not None:
                break
        if best is not None:
            x, y, w, h = best
            boxes.append([x / 640, y / hh, (x + w) / 640, (y + h) / hh])
    if not boxes:
        return None
    return [float(v) for v in np.median(np.array(boxes), axis=0)]


def step_shots(S, args, wd, meta):
    S.agent('camera', 'work', 'Trovo tagli e volto')
    shots = detect_shots(wd, meta)
    out = []
    for i, (a, b) in enumerate(shots):
        fb = detect_face(wd, meta, a, b)
        out.append({'t0': round(a, 3), 't1': round(b, 3), 'face': fb})
        S.log('camera', f"Inquadratura {i + 1}: {a:.2f}–{b:.2f} s, volto {'trovato' if fb else 'non trovato (uso il centro)'}.", tc=a)
    return out


def step_direct(S, args, words, shots):
    """Regista: blocchi di testo + parole chiave dalla voce."""
    S.agent('regista', 'work', 'Divido in blocchi e scelgo le parole chiave')
    kws = [k.strip() for k in (args.keywords or '').split(',') if k.strip()]
    toks = [norm(w[2]) for w in words]
    kwpos = {}
    for k in kws:
        kt = [norm(x) for x in k.split()]
        for i in range(len(toks) - len(kt) + 1):
            if toks[i:i + len(kt)] == kt and i not in kwpos:
                kwpos[i] = (len(kt), k)
                break
        else:
            S.log('regista', f'Parola chiave "{k}" non trovata nella voce: la salto.', 'warn')
    items, i = [], 0
    while i < len(words):
        if i in kwpos:
            n, k = kwpos[i]
            items.append({'kind': 'kw', 'words': words[i:i + n], 'label': k})
            i += n
        else:
            items.append({'kind': 'w', 'words': [words[i]]})
            i += 1
    blocks, cur = [], None

    def new_block():
        return {'lines': [], 'kw': None, 'after': []}

    def line_len(ws):
        return len(' '.join(w[2] for w in ws))

    def shot_idx(t):
        for k, s_ in enumerate(shots):
            if s_['t0'] - 1e-3 <= t < s_['t1']:
                return k
        return len(shots) - 1

    def first_t(b):
        for ln in b['lines']:
            return ln[0][0]
        return b['kw']['words'][0][0] if b['kw'] else None

    kw_starts = [it['words'][0][0] for it in items if it['kind'] == 'kw']
    prev_end = None
    for it in items:
        if cur is not None and first_t(cur) is not None and shot_idx(it['words'][0][0]) != shot_idx(first_t(cur)):
            blocks.append(cur); cur = None
        w0 = it['words'][0]
        gap = (w0[0] - prev_end) if prev_end is not None else 0
        if it['kind'] == 'kw':
            if cur is None or cur['kw'] is not None:
                if cur:
                    blocks.append(cur)
                cur = new_block()
            cur['kw'] = it
        else:
            w = it['words'][0]
            sentence_end = prev_end is not None and blocks is not None and cur and cur['lines'] and re.search(r'[.!?]$', cur['lines'][-1][-1][2])
            # measured: words that lead into the NEXT keyword open its block ("spendibile / e" above "super ricercata"),
            # only a closing phrase stays under the keyword ("dal mercato")
            lead_in = cur is not None and cur['kw'] is not None and any(0 < k_t - w[0] < 1.3 for k_t in kw_starts)
            if cur is None or gap > 0.55 or sentence_end or lead_in or (cur['kw'] is not None and len(cur['after']) >= 1 and (line_len(cur['after'][-1]) + 1 + len(w[2]) > 14 or gap > 0.28)):
                if cur:
                    blocks.append(cur)
                cur = new_block()
            target = cur['after'] if cur['kw'] is not None else cur['lines']
            if not target or line_len(target[-1]) + 1 + len(w[2]) > 14 or gap > 0.28 or re.search(r'[,;:]$', target[-1][-1][2]):
                if cur['kw'] is None and len(cur['lines']) >= 2:
                    blocks.append(cur)
                    cur = new_block()
                    target = cur['lines']
                target.append([w])
            else:
                target[-1].append(w)
        prev_end = it['words'][-1][1]
    if cur:
        blocks.append(cur)
    # mark keywords in transcript
    kwset = set()
    for b in blocks:
        if b['kw']:
            for w in b['kw']['words']:
                kwset.add((w[0], w[2]))
    for w in S.s['transcript']['words']:
        w[3] = (w[0], w[2]) in kwset
    S.save()
    nk = sum(1 for b in blocks if b['kw'])
    S.log('regista', f'{len(blocks)} blocchi di testo, {nk} parole chiave in {args.color}.')
    return blocks


def measure(plan_stub, reqs):
    tmp = os.path.join(WORK, 'measure_plan.json')
    json.dump(plan_stub, open(tmp, 'w'))
    r = subprocess.run(['node', os.path.join(HERE, 'render_overlay.js'), tmp, '-', '0', '0', 'layout'],
                       input=json.dumps(reqs), capture_output=True, text=True)
    if r.returncode == 3:
        raise RuntimeError('Font SF Pro mancante in engine/fonts (scaricalo dal pacchetto Apple).')
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-800:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def step_layout(S, args, meta, shots, blocks, flip=()):
    """Grafico: posizioni, tempi e dimensioni di ogni scritta (in unità 1080p)."""
    clean = lambda ws: [[w[0], w[1], re.sub(r"[.,;:!?…]+$", '', w[2]) or w[2]] for w in ws]
    blocks = [{'lines': [clean(l) for l in b['lines']], 'kw': b['kw'], 'after': [clean(l) for l in b['after']]} for b in blocks]
    S.agent('grafico', 'work', 'Impagino le scritte')
    land = meta['w'] >= meta['h']
    W, H = (1920, 1080) if land else (1080, 1920)
    scale = (meta['w'] / W) if not args.preview else (min(1.0, 1920 / max(meta['w'], meta['h'])) * meta['w'] / W)
    st = STYLE
    LS = st['line_size'] if land else 58
    stub = {'W': W, 'H': H, 'scale': 1, 'els': [], 'glowWhite': st['glow_white']}
    reqs = []
    for b in blocks:
        for ln in b['lines'] + b['after']:
            reqs.append([f'600 {LS}px IS', ' '.join(w[2] for w in ln)])
        if b['kw']:
            for s in kw_lines(b['kw']):
                reqs.append(['100px IK', s])
    fin = blocks[-1] if blocks and not blocks[-1]['kw'] and args.style == 'studio-verde' and len(blocks) > 1 else None
    if fin:
        ftxt = ' '.join(w[2] for ln in fin['lines'] for w in ln)
        ftxt = ftxt[:1].upper() + ftxt[1:]
        reqs.append([f'600 100px IS', ftxt])
    widths = measure(stub, reqs)
    wi = iter(widths)
    els = []

    def shot_at(t):
        for s in shots:
            if s['t0'] - 1e-3 <= t < s['t1']:
                return s
        return shots[-1]

    def first_word(b):
        return (b['lines'][0][0] if b['lines'] else b['kw']['words'][0] if b['kw'] else b['after'][0][0])[0]
    delays, prev_kw = [], None
    for b in blocks:
        d = 0.0
        if prev_kw is not None and b['lines']:
            d = min(0.5, max(0.0, prev_kw + 0.8 - first_word(b)))   # reference: the next line starts up to ~0.5 s after the voice
        delays.append(d)
        prev_kw = (b['kw']['words'][0][0] - 0.05) if b['kw'] else None
    starts = [first_word(b) + delays[i] for i, b in enumerate(blocks)]
    for bi, b in enumerate(blocks):
        DL = delays[bi]
        t_start = starts[bi]
        t_next = starts[bi + 1] if bi + 1 < len(blocks) else meta['dur'] + 1
        fade = [max(t_start + 0.2, t_next - 0.16), max(t_start + 0.32, t_next - 0.06)]
        if bi == len(blocks) - 1:
            fade = [meta['dur'] + 1, meta['dur'] + 1.2]
        lw = [next(wi) for _ in b['lines']]
        aw = [next(wi) for _ in b['after']]
        kl = kw_lines(b['kw']) if b['kw'] else []
        kw1 = [next(wi) for _ in kl]
        shot = shot_at(t_start)
        if fade[0] > shot['t1'] - 0.1 and shot['t1'] < meta['dur'] - 0.05:
            if STYLE.get('cut_move', True):
                # the block crosses the cut riding the camera and fades after it, as in the user's render:
                # pan cut: full until +0.06 s, gone at +0.21 s; cut into the final wide shot: +0.13 -> +0.33 s
                last_ = shots.index(shot) + 2 == len(shots)
                fade = [shot['t1'] + (0.13 if last_ else 0.06), shot['t1'] + (0.33 if last_ else 0.21)]
            else:
                fade = [shot['t1'] - 0.1, shot['t1']]
        f = cam_face(shot['face'] or [0.4, 0.2, 0.6, 0.55], land)
        fx0, fy0, fx1, fy1 = f[0] * W, f[1] * H, f[2] * W, f[3] * H
        if land:
            # the side with more free room; right side preferred on a tie (keywords then slide away from the face)
            left = (fx0 - 0.07 * W) > 1.1 * (0.93 * W - fx1)
            si = shots.index(shot)
            sides = SIDES.get('user') or STYLES[args.style].get('sides') or []
            if si < len(sides) and sides[si] in ('left', 'right'):
                left = sides[si] == 'left'   # the reference / the user's instruction wins over free room
            if f'b{bi}' in flip:
                left = not left
            # measured: the block drifts ~45 px/s TOWARD the face (null parented to the camera): keep 63 px free on that side
            reg = (0.07 * W, fx0 - 0.02 * W) if left else (fx1 + 0.02 * W + 63, 0.93 * W)
            regw = max(200, reg[1] - reg[0])
            kmax = st['kw_max'] if len(kl) == 1 else st['kw_max_multi']
            ks = min(kmax, 100 * (regw - st['slide']) / max(kw1)) if kl else 0
            ks = max(ks, 60) if kl else 0   # never wider than the free room (shrinks below the usual minimum only when it must)
            # lines drift ~50 px away from the face, keywords slide 80 px to the right: keep both inside the free room
            blockw = max([*(w_ + (63 if left else 0) for w_ in lw), *(w_ + (63 if left else 0) for w_ in aw), *(k * ks / 100 + st['slide'] for k in kw1), 1])
            x0 = (reg[1] - blockw) if left else reg[0]
            x0 = max(reg[0], min(x0, reg[1] - blockw))
            h_lines = len(b['lines']) * st['line_gap']
            h_kw = (ks * (1 + 0.86 * (len(kl) - 1)) + 18) if kl else 0
            h_after = len(b['after']) * st['line_gap']
            bh = h_lines + h_kw + h_after
            y0 = min(max(0.1 * H, (fy0 + fy1) / 2 - bh / 2), 0.9 * H - bh)
            align, ax = 'l', x0
            if not left and args.style == 'studio-verde':
                align, ax = 'c', (reg[0] + reg[1]) / 2   # measured: on the side shot the lines are centred and grow from the centre
            dx = 45 if left else -45
        else:
            ks = min(st['kw_max'], 100 * 0.82 * W / max(kw1)) if kl else 0
            h_lines = len(b['lines']) * st['line_gap']
            h_kw = (ks * (1 + 0.86 * (len(kl) - 1)) + 18) if kl else 0
            bh = h_lines + h_kw + len(b['after']) * st['line_gap']
            y0 = min(max(fy1 + 0.03 * H, 0.18 * H), 0.72 * H - bh)
            align, ax, dx = 'c', W / 2, 0
        y = y0
        cps = st['type_cps']

        def line_el(ln, y, dim_at, idx, held=False):
            text = ' '.join(w[2] for w in ln)
            chars, k = [], 0
            dl = DL if (held or ln in b['lines']) else 0.0
            for wj, w in enumerate(ln):
                for ci in range(len(w[2])):
                    chars.append(round(max(t_start, w[0] + dl) - 0.02 + ci / cps, 3))
                if wj < len(ln) - 1:
                    chars.append(round(max(t_start, ln[wj + 1][0] + dl) - 0.02, 3))
            return {'kind': 'line', 'id': f'b{bi}l{idx}', 'text': text, 'size': LS, 'x': ax, 'y': round(y, 1), 'align': align,
                    'chars': chars, 'dim': dim_at, 'fade': fade, 'drift': [dx, -20 if land else 0], 't0': t_start,
                    'words': [w[0] for w in ln], 'lag': round(dl, 3)}

        if fin is b and land:
            fw = next(wi)
            ln = [w for l_ in b['lines'] for w in l_]
            fsz = round(min(110, 100 * 0.453 * W / fw), 1)
            el = line_el(ln, 0, meta['dur'] + 1, 0, held=True)   # waits like the other lines so the previous keyword stays readable
            el['text'] = ftxt
            cx_ = min(max((fx0 + fx1) / 2, 0.08 * W + 0.453 * W / 2), 0.92 * W - 0.453 * W / 2)
            # measured: left-aligned so it writes left -> right, ending centred under the face
            el.update(size=fsz, x=round(cx_ - fw * fsz / 100 / 2, 1), align='l',
                      y=round(min(max(fy1 + 0.04 * H, 0.56 * H), 0.84 * H - fsz), 1), drift=[0, 0], rise=74, charrise=40)
            els.append(el)
            continue
        seq = b['lines']
        for li, ln in enumerate(seq):
            nxt = seq[li + 1][0][0] if li + 1 < len(seq) else (b['kw']['words'][0][0] if b['kw'] else fade[0] + 1)
            els.append(line_el(ln, y, nxt, li))
            y += st['line_gap']
        if b['kw']:
            kw = b['kw']
            a = round(kw['words'][0][0] - 0.05, 3)
            kx = ax - (st['slide'] / 2 if align == 'c' and land else 0)   # centred keyword: half the slide on each side
            els.append({'kind': 'kw', 'id': f'b{bi}k', 'lines': kl, 'size': round(ks, 1), 'x': round(kx, 1), 'y': round(y + 4, 1), 'align': align,
                        'a': a, 'sh': round(a + st['kw_sharp'], 3), 'fade': fade, 'color': args.color, 'sweep': bool(args.sweep),
                        'slide': st['slide'] if land else 0, 'drift': [0, 0], 't0': a, 'word': kw['words'][0][0], 'label': kw['label']})
            y += h_kw
        for li, ln in enumerate(b['after']):
            nxt = b['after'][li + 1][0][0] if li + 1 < len(b['after']) else fade[0] + 1
            els.append(line_el(ln, y, nxt, 10 + li))
            y += st['line_gap']
    plan = {'W': W, 'H': H, 'scale': scale, 'els': els, 'glowWhite': st['glow_white']}
    S.log('grafico', f'{len(els)} scritte impaginate (SF Pro Semibold {LS}px, parole chiave SF Pro Black Italic).')
    for e in els:
        if e['kind'] == 'kw':
            S.log('grafico', f"Parola chiave \"{' '.join(e['lines'])}\" a {e['a']:.2f} s, {args.color}, bagliore esterno"
                  + (', light sweep' if e['sweep'] else '') + '.', tc=e['a'])
    return plan


# ---- other styles measured from the reference videos (docs/analisi-riferimenti-2.md, -3.md) ----
STYLES = {
    # sides: lato delle scritte per inquadratura, misurato sul render approvato (1ª inquadratura frontale: a sinistra)
    'studio-verde': {'name': 'Studio verde', 'kw_color': '#00FE38', 'sides': ['left', 'right']},
    'titolo-elegante': {'name': 'Titolo elegante', 'kw_color': '#FFD23F', 'kw_font': 'NY', 'kw_entry': 'lightup', 'kw_size': 128,
                        'cap_font': 'IS', 'cap_weight': '600 ', 'cap_size': 44, 'cap_upper': False, 'cap_words': 3, 'cap_chars': 18,
                        'cap_glow': [[24, .55, '#FFFFFF'], [10, .7, '#FFFFFF']], 'cap_pop': False, 'two_lines': False},
    'hormozi': {'name': 'Hormozi', 'kw_color': '#FF2E4D', 'cap_font': 'SFH', 'cap_weight': '', 'cap_size': 74, 'cap_upper': True,
                'cap_words': 4, 'cap_chars': 22, 'cap_glow': None, 'cap_hard': 4, 'cap_pop': True, 'two_lines': True},
    'neon-titoli': {'name': 'Neon titoli', 'kw_color': '#FF3030', 'kw_font': 'SFB', 'kw_entry': 'wipe', 'kw_size': 118, 'kw_upper': True,
                    'cap_font': 'SFX', 'cap_weight': '', 'cap_size': 62, 'cap_upper': False, 'cap_words': 2, 'cap_chars': 14,
                    'cap_glow': [[34, .85, '#FFFFFF'], [12, .9, '#FFFFFF']], 'cap_pop': True, 'two_lines': False},
}


def step_direct_caps(S, args, words, shots, sty):
    """Regista (stili a didascalie): frasi brevi a tempo di voce + parole chiave."""
    S.agent('regista', 'work', 'Divido la voce in frasi brevi')
    kws = [k.strip() for k in (args.keywords or '').split(',') if k.strip()]
    toks = [norm(w[2]) for w in words]
    kwpos = {}
    for k in kws:
        kt = [norm(x) for x in k.split()]
        for i in range(len(toks) - len(kt) + 1):
            if toks[i:i + len(kt)] == kt and not any(j in kwpos for j in range(i, i + len(kt))):
                kwpos[i] = (len(kt), k); break
        else:
            S.log('regista', f'Parola chiave "{k}" non trovata nella voce: la salto.', 'warn')

    def shot_idx(t):
        for k_, s_ in enumerate(shots):
            if s_['t0'] - 1e-3 <= t < s_['t1']:
                return k_
        return len(shots) - 1
    phrases, cur, i = [], [], 0
    while i < len(words):
        w = words[i]
        if i in kwpos:
            n, k = kwpos[i]
            if cur:
                phrases.append({'words': cur, 'kw': None}); cur = []
            phrases.append({'words': words[i:i + n], 'kw': k}); i += n; continue
        gap = w[0] - cur[-1][1] if cur else 0
        txt = ' '.join(x[2] for x in cur + [w])
        if cur and (len(cur) >= sty['cap_words'] or len(txt) > sty['cap_chars'] or gap > 0.25 or re.search(r'[.!?,;:]$', cur[-1][2])
                    or shot_idx(w[0]) != shot_idx(cur[0][0])):
            phrases.append({'words': cur, 'kw': None}); cur = []
        cur.append(w); i += 1
    if cur:
        phrases.append({'words': cur, 'kw': None})
    # merge captions that would flash by (measured references hold each caption ~0.5-1 s)
    merged = []
    for k_, p_ in enumerate(phrases):
        nxt = phrases[k_ + 1]['words'][0][0] if k_ + 1 < len(phrases) else p_['words'][-1][1] + 0.6
        if merged and not merged[-1]['kw'] and not p_['kw'] and merged[-1]['_short'] \
                and len(' '.join(w[2] for w in merged[-1]['words'] + p_['words'])) <= sty['cap_chars'] + 8 \
                and shot_idx(p_['words'][0][0]) == shot_idx(merged[-1]['words'][0][0]):
            merged[-1]['words'] += p_['words']
        else:
            merged.append(dict(p_))
        merged[-1]['_short'] = (nxt - merged[-1]['words'][0][0]) < 0.5
    phrases = [{'words': p_['words'], 'kw': p_['kw'], 'pre': 0} for p_ in merged]
    # a caption that would flash right before a keyword joins it (two-line styles: white line + coloured keyword line)
    out_ = []
    for k_, p_ in enumerate(phrases):
        if out_ and p_['kw'] and not out_[-1]['kw'] and p_['words'][0][0] - out_[-1]['words'][0][0] < 0.5:
            prev = out_[-1]
            if (sty['two_lines'] or sty.get('kw_entry') == 'wipe') and len(prev['words']) <= 3:
                out_[-1] = {'words': prev['words'] + p_['words'], 'kw': p_['kw'], 'pre': len(prev['words'])}
                continue
            if len(out_) >= 2 and not out_[-2]['kw'] and len(' '.join(w[2] for w in out_[-2]['words'] + prev['words'])) <= sty['cap_chars'] + 8:
                out_[-2]['words'] += prev['words']; out_.pop()
        out_.append(p_)
    phrases = out_
    kwset = {(w[0], w[2]) for p in phrases if p['kw'] for w in p['words']}
    for w in S.s['transcript']['words']:
        w[3] = (w[0], w[2]) in kwset
    S.save()
    S.log('regista', f"{len(phrases)} frasi, {sum(1 for p in phrases if p['kw'])} parole chiave in {args.color} (stile {sty['name']}).")
    return phrases


def step_layout_caps(S, args, meta, shots, phrases, sty, flip=()):
    S.agent('grafico', 'work', 'Impagino le didascalie')
    land = meta['w'] >= meta['h']
    W, H = (1920, 1080) if land else (1080, 1920)
    scale = (meta['w'] / W) if not args.preview else (min(1.0, 1920 / max(meta['w'], meta['h'])) * meta['w'] / W)
    reqs = []
    for p_ in phrases:
        reqs.append([f"{sty.get('cap_weight', '')}100px {sty['cap_font']}", ' '.join(w[2] for w in p_['words'])])
        if p_['kw'] and sty.get('kw_font'):
            reqs.append([f"100px {sty['kw_font']}", p_['kw']])
            if p_.get('pre'):
                reqs.append([f"100px {sty['kw_font']}", ' '.join(w[2] for w in p_['words'][:p_['pre']])])
    widths = iter(measure({'W': W, 'H': H, 'scale': 1, 'els': [], 'glowWhite': []}, reqs))
    els = []

    def shot_at(t):
        return next((s_ for s_ in shots if s_['t0'] - 1e-3 <= t < s_['t1']), shots[-1])
    starts = [p_['words'][0][0] - 0.02 for p_ in phrases]
    for pi, p_ in enumerate(phrases):
        a = round(starts[pi], 3)
        b = starts[pi + 1] if pi + 1 < len(phrases) else meta['dur'] + 0.5
        b = min(b, p_['words'][-1][1] + 0.9) if pi + 1 < len(phrases) and b - p_['words'][-1][1] > 0.9 else b
        sh_ = shot_at(a)
        if b > sh_['t1'] and sh_['t1'] < meta['dur'] - 0.05:
            b = sh_['t1']
        f = cam_face(sh_['face'] or [0.4, 0.2, 0.6, 0.55], land)
        fx0, fy0, fx1, fy1 = f[0] * W, f[1] * H, f[2] * W, f[3] * H
        cx = (fx0 + fx1) / 2
        side = f'p{pi}' in flip
        text = ' '.join(w[2] for w in p_['words'])
        wcap = next(widths)
        wkw = next(widths) if p_['kw'] and sty.get('kw_font') else None
        wpre = next(widths) if p_['kw'] and sty.get('kw_font') and p_.get('pre') else None
        if p_['kw'] and sty.get('kw_font'):
            kt = p_['kw'].upper() if sty.get('kw_upper') else p_['kw'][:1].upper() + p_['kw'][1:]
            lines = [kt]
            if wpre:
                pt = ' '.join(w[2] for w in p_['words'][:p_['pre']])
                lines = [pt.upper() if sty.get('kw_upper') else pt, kt]
                wkw = max(wkw, wpre)
            ks = min(sty['kw_size'], 0.84 * W / (wkw / 100) if wkw else sty['kw_size'])
            if ks < 80 and len(kt.split()) > 1:
                half = len(kt.split()) // 2 + len(kt.split()) % 2
                lines = [' '.join(kt.split()[:half]), ' '.join(kt.split()[half:])]
                ks = min(sty['kw_size'], ks * 1.7)
            hb = ks * (1 + .92 * (len(lines) - 1))
            lead = (els[-1]['size'] * 1.1) if sty['kw_entry'] == 'lightup' and els and els[-1]['kind'] == 'cap' else 0
            y = min(max(fy1 + 0.02 * H + lead, 0.12 * H + lead), (0.86 if land else 0.7) * H - hb)
            x_ = cx if not side else (0.75 * W if cx < W / 2 else 0.25 * W)
            x_ = min(max(x_, 0.06 * W + ks * 2), W - 0.06 * W - ks * 2) if land else W / 2
            # an elegant title keeps the phrase before it on screen, small, just above (as in the reference)
            if sty['kw_entry'] == 'lightup' and els and els[-1]['kind'] == 'cap':
                pc = els[-1]; pc['b'] = max(pc['b'], b); pc['y'] = y - pc['size'] * 1.05; pc['x'] = x_
            els.append({'kind': 'kw', 'id': f'p{pi}', 'lines': lines, 'size': round(ks, 1), 'x': x_, 'y': round(y, 1), 'align': 'c',
                        'a': a, 'sh': round(a + 0.25, 3), 'fade': [b - 0.08, b], 'color': args.color, 'sweep': bool(args.sweep),
                        'entry': sty['kw_entry'], 'font': sty['kw_font'], 'slide': 0, 'drift': [0, 0], 't0': a, 'word': p_['words'][0][0],
                        'label': p_['kw']})
            continue
        size = sty['cap_size'] if land else sty['cap_size'] * 1.05
        cap_t = text.upper() if sty['cap_upper'] else text
        if sty['two_lines'] and p_.get('pre'):
            ws = cap_t.split()
            lt = [' '.join(ws[:p_['pre']]), ' '.join(ws[p_['pre']:])]
            lines = [{'t': lt[0], 'c': '#FFFFFF'}, {'t': lt[1], 'c': args.color}]
        elif sty['two_lines']:
            ws = cap_t.split()
            if len(ws) > 1:
                half = (len(ws) + 1) // 2
                lt = [' '.join(ws[:half]), ' '.join(ws[half:])]
            else:
                lt = [cap_t]
            lines = [{'t': lt[0], 'c': '#FFFFFF'}] + ([{'t': lt[1], 'c': args.color}] if len(lt) > 1 else [])
            if p_['kw'] and len(lt) == 1:
                lines[0]['c'] = args.color
        else:
            lines = [{'t': cap_t, 'c': '#FFFFFF'}]
        size = min(size, 0.86 * W / max(0.01, wcap / 100 * (0.55 if sty['two_lines'] and len(lines) > 1 else 1)))
        hb = size * (1 + 1.0 * (len(lines) - 1))
        y = min(max(fy1 + 0.08 * H, 0.12 * H), (0.88 if land else 0.72) * H - hb)   # below the chin even when the head drops
        x_ = cx if not side else (0.75 * W if cx < W / 2 else 0.25 * W)
        if land:
            x_ = min(max(x_, 0.06 * W + 300), W - 0.06 * W - 300)
        else:
            x_ = W / 2
        els.append({'kind': 'cap', 'id': f'p{pi}', 'lines': lines, 'size': round(size, 1), 'font': f"{sty.get('cap_weight', '')}{''}{sty['cap_font']}".strip(),
                    'x': round(x_, 1), 'y': round(y, 1), 'lh': 1.0, 'a': a, 'b': round(b, 3), 'pop': sty['cap_pop'],
                    'glow': sty.get('cap_glow'), 'hard': sty.get('cap_hard', 0), 'skew': 0, 'words': [w[0] for w in p_['words']], 'fade': [b, b],
                    'iskw': bool(p_['kw']), 'text': text})
    for e in els:
        if e['kind'] == 'cap' and sty.get('cap_weight'):
            e['font'] = sty['cap_font']; e['weight'] = sty['cap_weight']
    plan = {'W': W, 'H': H, 'scale': scale, 'els': els, 'glowWhite': STYLE['glow_white']}
    S.log('grafico', f"{len(els)} didascalie impaginate (stile {sty['name']}).")
    for e in els:
        if e['kind'] == 'kw':
            S.log('grafico', f"Titolo \"{' '.join(e['lines'])}\" a {e['a']:.2f} s, {args.color}.", tc=e['a'])
    return plan


def cam_face(f, land):
    """Face box as it appears after the camera push (anchored on the face centre), with the average zoom."""
    s = (AE['z1'] if STYLE.get('cam_model') == 'ae' and land else (STYLE['base_zoom'] if land else STYLE['base_zoom_v']) + STYLE['push'] + 0.04 + STYLE['punch'])  # worst case: end of the push + a punch
    cx, cy = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2
    hw, hh = (f[2] - f[0]) / 2 * s, (f[3] - f[1]) / 2 * s
    return [cx - hw, cy - hh, cx + hw, cy + hh * 1.3]   # the detector stops at the mouth: keep the chin free too


SIDES = {}


def apply_edits(plan, ed):
    """Patches from the editor, per element id: dx, dy (design px), dt (s), text, color, size, sweep."""
    patches = ed.get('patches', ed)
    n = 0
    for k, p in patches.items():   # camera cuts: 'cut<i>' -> intensity of the move on that cut
        if k.startswith('cut') and isinstance(p, dict) and 'cutk' in p:
            try:
                plan.setdefault('cutk', {})[str(int(k[3:]))] = max(0.0, min(2.0, float(p['cutk'])))
                n += 1
            except ValueError:
                pass
    # elements deleted in the editor
    gone = {k for k, p in patches.items() if isinstance(p, dict) and p.get('del')}
    if gone:
        plan['els'] = [e for e in plan['els'] if e['id'] not in gone]
        n += len(gone)
    # elements added in the editor (text or keyword), built with the same fields the overlay uses
    for k, p in patches.items():
        a = isinstance(p, dict) and p.get('add')
        if not a or p.get('del') or a.get('kind') not in ('line', 'kw'):
            continue
        e = json.loads(json.dumps(a))
        e['id'] = k
        try:
            for f2 in ('size', 'x', 'y'):
                e[f2] = float(e[f2])
            e['fade'] = [float(v) for v in e['fade']][:2]
            if e['kind'] == 'line':
                e['text'] = str(e['text'])[:80]
                e['chars'] = [float(v) for v in e['chars']]
            else:
                e['lines'] = [str(x)[:40] for x in e['lines']][:3]
                for f2 in ('a', 'sh', 'word', 't0'):
                    e[f2] = float(e[f2])
                if not re.fullmatch(r'#[0-9A-Fa-f]{6}', str(e.get('color', ''))):
                    e['color'] = '#00FE38'
        except (KeyError, TypeError, ValueError):
            continue
        e['added'] = True
        plan['els'].append(e)
    for e in plan['els']:
        p = patches.get(e['id'])
        if not p:
            continue
        n += 1
        hd = float(p.get('hold', 0) or 0)   # longer / shorter on screen
        if hd:
            if 'fade' in e:
                e['fade'] = [round(v + hd, 3) for v in e['fade']]
            for k in ('dim', 'b'):
                if isinstance(e.get(k), (int, float)):
                    e[k] = round(e[k] + hd, 3)
        it = float(p.get('inT', 0) or 0)   # entry moved in the editor (keyframe dragged), exit unchanged
        if it:
            if 'chars' in e:
                e['chars'] = [round(v + it, 3) for v in e['chars']]
            for k in ('a', 'sh', 't0'):
                if isinstance(e.get(k), (int, float)):
                    e[k] = round(e[k] + it, 3)
        dt = float(p.get('dt', 0) or 0)
        if dt:
            for k in ('a', 'sh', 'b', 't0', 'dim', 'word'):
                if k in e and isinstance(e[k], (int, float)):
                    e[k] = round(e[k] + dt, 3)
            for k in ('fade', 'chars', 'words'):
                if k in e:
                    e[k] = [round(v + dt, 3) for v in e[k]]
        e['x'] = round(e['x'] + float(p.get('dx', 0) or 0), 1)
        e['y'] = round(e['y'] + float(p.get('dy', 0) or 0), 1)
        if p.get('size'):
            e['size'] = float(p['size'])
        if p.get('color') and e['kind'] == 'kw' and re.fullmatch(r'#[0-9A-Fa-f]{6}', p['color']):
            e['color'] = p['color']
        if 'zoom' in p and e['kind'] == 'kw':
            e['punch'] = max(0.0, min(0.25, float(p['zoom'] or 0)))
        if 'sweep' in p and e['kind'] == 'kw':
            e['sweep'] = bool(p['sweep'])
        if p.get('text'):
            t = str(p['text'])[:80]
            if e['kind'] == 'line':
                c0, c1 = e['chars'][0], e['chars'][-1]
                e['text'] = t
                e['chars'] = [round(c0 + (c1 - c0) * i / max(1, len(t) - 1), 3) for i in range(len(t))]
            elif e['kind'] == 'kw':
                e['lines'] = t.split('/') if '/' in t else [t]
                e['lines'] = [x.strip() for x in e['lines'] if x.strip()]
            elif e['kind'] == 'cap':
                parts = [x.strip() for x in t.split('/')]
                for i, ln in enumerate(e['lines']):
                    if i < len(parts):
                        ln['t'] = parts[i]
    return n


def kw_lines(kw):
    ws = [w[2] for w in kw['words']]
    label = kw['label']
    if len(ws) == 1:
        return [label.upper()]
    return label.split()


def cam_curve(meta, shots, plan, n, fps):
    """Operatore camera: spinta lenta per inquadratura + punch-in sulle parole chiave (anchor sul volto)."""
    st = STYLE
    kws = [e for e in plan['els'] if e['kind'] == 'kw' or (e['kind'] == 'cap' and e.get('iskw'))]

    def eo(u):
        u = min(1, max(0, u)); return 1 - (1 - u) ** 3

    def eio(u):
        u = min(1, max(0, u)); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2

    def p(t, a, b):
        return min(1, max(0, (t - a) / (b - a)))
    # a keyword zoom must not be returning while the camera moves through a cut: if its zoom out would overlap
    # the cut move, it finishes just before the move starts (the user's render keeps the zoom still across cuts)
    pout = {}
    for k in kws:
        o = k['fade'][0]
        for s_ in shots[:-1]:
            mv = s_['t1'] - 0.45
            if o < s_['t1'] + 0.2 and o + st['punch_out'] > mv and k['a'] < mv:
                o = max(k['a'] + st['punch_in'], mv - st['punch_out'])
        pout[id(k)] = o
    ae = STYLE.get('cam_model') == 'ae'
    W_ = plan.get('W', 1920)

    def side_of(k):   # the picture slides away from the side the texts are on
        xs = [e['x'] for e in plan['els'] if shots[k]['t0'] - 1e-3 <= (e['chars'][0] if e['kind'] == 'line' else e.get('a', 0)) < shots[k]['t1']]
        return 1.0 if not xs or sum(xs) / len(xs) < W_ / 2 else -1.0
    sides = [side_of(k) for k in range(len(shots))]

    def push(k, t):   # measured push of a first shot: (scale, picture slide)
        sh = shots[k]; L_ = max(0.5, sh['t1'] - sh['t0'])
        u = eo(p(t, sh['t0'] + AE['start'], sh['t0'] + AE['start'] + min(AE['dur'], max(0.6, L_ - AE['start']))))
        return AE['z0'] + (AE['z1'] - AE['z0']) * u, sides[k] * AE['pan'] * u
    end_scale = []
    for k in range(len(shots)):
        end_scale.append(push(k, shots[k]['t1'])[0] if k == 0 else end_scale[k - 1])
    out = []
    for i in range(n):
        t = i / fps
        sh_ = next((s for s in shots if s['t0'] - 1e-3 <= t < s['t1']), shots[-1])
        f = sh_['face'] or [0.4, 0.2, 0.6, 0.55]
        ax, ay = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2
        L = max(0.5, sh_['t1'] - sh_['t0'])
        dxp = 0.0
        b0 = STYLE['base_zoom'] if meta['w'] >= meta['h'] else STYLE['base_zoom_v']
        k0 = shots.index(sh_)
        if ae and (k0 == 0 or len(shots) == 1):
            s, dxp = push(k0, t)
        elif ae and sh_ is not shots[-1]:
            s = end_scale[k0]   # held through the shot, as measured (1.607x before and after the cut)
        elif k0 > 0 and sh_ is not shots[-1] and STYLE.get('cut_move', True):
            # same zoom on both sides of a cut, as in the user's render (1.595x before and after): start where the last shot ended
            s = b0 + STYLE['push'] + 0.04 * p(t, sh_['t0'], sh_['t0'] + L)
        else:
            s = b0 + STYLE['push'] * p(t, sh_['t0'], sh_['t0'] + L)
        if sh_ is shots[-1] and len(shots) > 1:   # last shot: pull back (measured "zoom out finale")
            # measured on the user's render: starts 14.7 % wider-than-final and settles in 0.6 s (ease-out)
            ck_ = float(plan.get('cutk', {}).get(str(len(shots) - 2), 1.0)) if STYLE.get('cut_move', True) else 1.0
            # measured on the user's AE render (25 dic): 1.215x right after the cut, the zoom keeps the speed it had
            # before the cut (-0.6 %/frame), peaks at 0.06 s and settles by 0.6 s: g(tau) = (1 + 7.81 tau) e^(-10.5 tau)
            tau = max(0.0, t - sh_['t0'])
            s = (AE['z_end'] if ae else 1.0) + 0.163 * ck_ * (1 + 7.81 * tau) * math.exp(-10.5 * tau)
        for k in kws:   # a keyword zoom that is still returning at a cut carries on through it (no jump)
            if k['a'] <= t + 1e-6:
                s += k.get('punch', 0.0 if ae else st['punch']) * eo(p(t, k['a'], k['a'] + st['punch_in'])) * (1 - eio(p(t, pout[id(k)], pout[id(k)] + st['punch_out'])))
        dx = 0.0
        if STYLE.get('cut_move', True) and len(shots) > 1:
            # movement through every camera cut, measured on the user's After Effects render (null-object follow):
            # the camera speeds up into the cut and keeps going, slowing down, after it (same speed on both sides)
            k_ = shots.index(sh_)
            nxt = shots[k_ + 1] if k_ + 1 < len(shots) else None
            to_last = nxt is shots[-1]
            ck = plan.get('cutk', {})   # intensity per cut set in the editor (1 = as measured, 0 = off)
            if nxt is not None:
                kc = float(ck.get(str(k_), 1.0))
                u = p(t, sh_['t1'] - (0.40 if to_last else 0.38), sh_['t1'])
                if to_last:   # into the final wide shot: the zoom out speeds up into the cut (-4.2 % in 0.40 s, ease-in)
                    s *= 1 - 0.042 * kc * u * u * u
                else:         # pan: the picture slides 5 % of the width in 0.38 s, accelerating
                    dx = -0.05 * kc * u * u
            if k_ > 0 and sh_ is not shots[-1]:   # after the cut: keeps sliding, slowing down (12.5 % of the width, tau 0.45 s)
                dx += 0.125 * float(ck.get(str(k_ - 1), 1.0)) * math.exp(-(t - sh_['t0']) / 0.45)
        mg = max(0.0, (s - 1) / 2 - abs(ax - 0.5) * (s - 1))   # never show the edge of the picture
        tot = max(-mg, min(mg, dx + dxp))
        out.append([round(s, 5), round(ax, 4), round(ay, 4), round(tot, 5), round(tot - dxp, 5)])
    mark_carry(plan, shots)
    plan['camdx'] = [c[4] for c in out]; plan['camfps'] = fps   # texts ride the cut move only, not the push
    plan['cam_sides'] = sides
    return out


def mark_carry(plan, shots):
    """Elements that are still on screen after the cut that ends their shot keep moving with the motion they had
    (like layers parented to the same null): continuous position, no jump at the cut."""
    for e in plan['els']:
        e.pop('carry', None)
        t0 = e['chars'][0] if e['kind'] == 'line' else e.get('a', e.get('t0', 0))
        k = next((i for i, s_ in enumerate(shots) if s_['t0'] - 1e-3 <= t0 < s_['t1']), len(shots) - 1)
        if k < len(shots) - 1 and e['fade'][1] > shots[k]['t1'] + 1e-3:
            kc = float(plan.get('cutk', {}).get(str(k), 1.0)) if STYLE.get('cut_move', True) else 0.0
            e['carry'] = {'t': round(shots[k]['t1'], 4), 'last': k + 1 == len(shots) - 1, 'kc': kc}


def text_dx(e, t, camdx, fps):
    """Horizontal shift of one text element (fraction of the width) at time t."""
    if not camdx:
        return 0.0
    i = min(len(camdx) - 1, max(0, int(t * fps + 1e-6)))   # same frame index as the camera
    c = e.get('carry')
    if not c or t < c['t']:
        return camdx[i]
    if c['last']:
        return 0.0
    # exact continuation of the measured move: -5 % reached at the cut, then the after-cut slide (12.5 %, tau 0.45 s)
    kc = c.get('kc', 1.0)
    return -0.05 * kc - 0.125 * kc * (1 - math.exp(-(t - c['t']) / 0.45))


def make_proxy(S, wd, meta):
    src = os.path.join(wd, 'src.mp4')
    land = meta['w'] >= meta['h']
    sc = 'scale=1280:-2' if land else 'scale=-2:1280'
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', os.path.join(wd, 'audio.wav'), '-map', '0:v', '-map', '1:a', '-vf', sc,
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-g', '12', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
        '-movflags', '+faststart', '-shortest', os.path.join(wd, 'proxy.mp4')])
    n = max(8, min(60, int(meta['dur'] * 4)))
    tw, th = (160, 90) if land else (90, 160)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f"fps={n / meta['dur']:.4f},scale={tw}:{th},tile={n}x1", '-frames:v', '1', '-q:v', '5',
        os.path.join(wd, 'strip.jpg')])
    json.dump({'n': n, 'tw': tw, 'th': th}, open(os.path.join(wd, 'strip.json'), 'w'))
    S.log('montaggio', f'Proxy per l\'editor pronto (1280 px) e {n} miniature per la timeline.')


def step_audio(S, wd):
    S.agent('mixer', 'work', 'Porto la voce a −14 LUFS')
    src = os.path.join(wd, 'src.mp4')
    j = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(j[j.rindex('{'):j.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = os.path.join(wd, 'audio.wav')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ar', '48000', out])
    S.log('mixer', f"Voce da {float(m['input_i']):.1f} a −14 LUFS. Niente musica (la metti tu), nessun effetto sonoro (non richiesto).")
    return out


def step_render(S, args, wd, meta, plan, cam, fps):
    import cv2
    from PIL import Image
    S.agent('grafico', 'work', 'Renderizzo le scritte')
    n = len(cam)
    pp = os.path.join(wd, 'plan.json')
    json.dump(plan, open(pp, 'w'))
    ovd = os.path.join(wd, 'ov')
    shutil.rmtree(ovd, ignore_errors=True)
    t = time.time()
    proc = subprocess.Popen(['node', os.path.join(HERE, 'render_overlay.js'), pp, ovd, str(fps), str(n)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t_ov = time.time()
    for line in proc.stdout:
        if line.startswith('frame'):
            k = int(line.split()[1])
            S.s['rp'] = {'ph': 'scritte', 'k': k, 'n': n, 't0': round(t_ov, 1)}
            S.agent('grafico', 'work', f'Scritte: fotogramma {k} di {n}')
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError('Render scritte fallito: ' + proc.stderr.read()[-600:])
    S.log('grafico', f'{n} fotogrammi di scritte pronti in {time.time() - t:.0f} s.')
    S.agent('grafico', 'done', 'Scritte pronte')
    S.agent('montaggio', 'work', 'Unisco video, camera e scritte')
    OW = int(round(plan['W'] * plan['scale'] / 2) * 2)
    OH = int(round(plan['H'] * plan['scale'] / 2) * 2)
    outp = os.path.join(wd, 'out.mp4')
    # an untagged HD/4K source is BT.709 like every player assumes; a tagged one keeps its own matrix
    cin = ':in_color_matrix=bt709' if meta.get('matrix', 'unknown') == 'unknown' and max(meta['w'], meta['h']) >= 1280 else ''
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(wd, 'src.mp4'), '-vf', f'scale={OW}:{OH}{cin}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                          stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(fps), '-i', '-',
                           '-i', os.path.join(wd, 'audio.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium' if args.preview else 'slow',
                           '-crf', '18' if args.preview else '15', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                           '-pix_fmt', 'yuv420p', *BT709, '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', '-shortest', outp],
                          stdin=subprocess.PIPE)
    cur, fr = -1, None
    nsrc = int(meta['dur'] * meta['fps'])
    t_cp = time.time()
    for i in range(n):
        need = min(nsrc - 1, int(i / fps * meta['fps'] + 1e-6))
        while cur < need:
            buf = rd.stdout.read(OW * OH * 3)
            if len(buf) < OW * OH * 3:
                break
            fr = np.frombuffer(buf, np.uint8).reshape(OH, OW, 3); cur += 1
        s, ax, ay = cam[i][:3]
        dx = cam[i][3] if len(cam[i]) > 3 else 0.0
        M = np.array([[s, 0, ax * OW * (1 - s) + dx * OW], [0, s, ay * OH * (1 - s)]], np.float32)
        g = cv2.warpAffine(fr, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        ov = np.asarray(Image.open(os.path.join(ovd, f'{i:05d}.png')).convert('RGBA'))
        if ov.shape[0] != OH or ov.shape[1] != OW:
            ov = cv2.resize(ov, (OW, OH), interpolation=cv2.INTER_AREA)
        a = ov[:, :, 3:4].astype(np.float32) / 255.0
        o = (g.astype(np.float32) * (1 - a) + ov[:, :, :3].astype(np.float32) * a).clip(0, 255).astype(np.uint8)
        wr.stdin.write(o.tobytes())
        if i % LIVE_EVERY == 0:
            # a small frame of the edit just made, so Jarvis can show the video growing while it renders
            jp = os.path.join(wd, f'live_{i:05d}.jpg')
            cv2.imwrite(jp, cv2.cvtColor(cv2.resize(o, (640, int(640 * OH / OW))), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
            S.s.setdefault('live_frames', []).append({'t': round(i / fps, 2), 'file': jp})
            S.s['rp'] = {'ph': 'video', 'k': i, 'n': n, 't0': round(t_cp, 1)}
            S.agent('montaggio', 'work', f'Video: fotogramma {i} di {n}')
    wr.stdin.close(); wr.wait(); rd.kill()
    if wr.returncode != 0:
        raise RuntimeError('Codifica video fallita')
    S.log('montaggio', f'Video unito: {OW}×{OH}, {fps} fps.')
    return outp, (OW, OH)


def boxes(plan, wd):
    pp = os.path.join(wd, 'plan.json')
    json.dump(plan, open(pp, 'w'))
    r = subprocess.run(['node', os.path.join(HERE, 'render_overlay.js'), pp, '-', '0', '0', 'boxes'], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-600:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def face_overlap(plan, shots, cam, fps, bx):
    W, H = plan['W'], plan['H']
    EL = {e['id']: e for e in plan['els']}
    bad = []
    for b in bx:
        for t in np.arange(max(0, b['t0']), min(b['t1'], len(cam) / fps), 0.1):
            i = min(len(cam) - 1, int(t * fps))
            sh_ = next((s for s in shots if s['t0'] - 1e-3 <= t < s['t1']), shots[-1])
            if not sh_['face']:
                continue
            s, ax, ay = cam[i][:3]
            dxc = cam[i][3] if len(cam[i]) > 3 else 0.0
            ce = EL.get(b['id'], {}).get('carry')
            if ce and t >= ce['t']:   # leaving across the cut (fading over the next shot, as in the user's render)
                continue
            f = sh_['face']
            rel = (text_dx(EL.get(b['id'], {}), t, plan.get('camdx'), plan.get('camfps', fps)) - dxc) if b['id'] in EL else 0.0
            fx0 = (s * f[0] + ax * (1 - s) - rel) * W; fx1 = (s * f[2] + ax * (1 - s) - rel) * W   # texts ride the camera; carried ones keep their own motion
            fy0 = (s * f[1] + ay * (1 - s)) * H; fy1 = (s * (f[3] + 0.15 * (f[3] - f[1])) + ay * (1 - s)) * H
            ix = min(fx1, b['x1']) - max(fx0, b['x0']); iy = min(fy1, b['y1']) - max(fy0, b['y0'])
            if ix > 4 and iy > 4:
                bad.append((b['id'], round(float(t), 2)))
                break
    return bad


def cut_smoothness(cam, shots, fps):
    """Camera speed just before and just after every cut, in % per frame at 60 fps (zoom: relative scale change,
    pan: change of the picture offset in % of the width). A jump in speed reads as a small lag on the cut."""
    out, k = [], 60.0 / fps
    for sh in shots[1:]:
        ic = int(math.ceil(sh['t0'] * fps - 1e-6))
        # the cut frame is where the framing jumps (anchor or scale), within 2 frames of the detected cut
        cand = [i for i in range(ic - 2, ic + 3) if 1 <= i < len(cam)]
        if cand:
            ic = max(cand, key=lambda i: abs(cam[i][0] / cam[i - 1][0] - 1) + abs(cam[i][1] - cam[i - 1][1]) + abs(cam[i][2] - cam[i - 1][2]))
        if ic < 2 or ic + 1 >= len(cam):
            continue
        zb = (cam[ic - 1][0] / cam[ic - 2][0] - 1) * 100 / k
        za = (cam[ic + 1][0] / cam[ic][0] - 1) * 100 / k
        pb = (cam[ic - 1][3] - cam[ic - 2][3]) * 100 / k
        pa = (cam[ic + 1][3] - cam[ic][3]) * 100 / k
        res = []
        for what, b_, a_ in (('zoom', zb, za), ('panoramica', pb, pa)):
            # at 30 fps (previews) one step covers twice the time, so part of the normal acceleration counts as a jump
            tol = max(0.15, (0.4 if fps >= 50 else 0.5) * max(abs(b_), abs(a_)))
            res.append((abs(a_ - b_) / tol, what, b_, a_))
        worst = max(res)
        out.append({'t': round(sh['t0'], 3), 'zoom': [round(zb, 3), round(za, 3)], 'pan': [round(pb, 3), round(pa, 3)],
                    'worst': round(worst[0], 2), 'what': worst[1], 'b': round(worst[2], 2), 'a': round(worst[3], 2), 'ok': worst[0] <= 1.0})
    return out


def step_checks(S, args, wd, meta, plan, shots, cam, fps, outp, words):
    S.agent('controllo', 'work', 'Misuro tutto prima della consegna')
    checks = []
    st = STYLE

    def add(agent, name, val, goal, ok, warn=False):
        st_ = 'ok' if ok else ('warn' if warn else 'fail')
        checks.append({'name': name, 'val': val, 'goal': goal, 'ok': bool(ok or warn), 'state': st_, 'agent': agent})
        S.agent(agent, 'done' if ok or warn else 'fail', {'ok': 'OK: ', 'warn': 'Avviso: ', 'fail': 'Bocciato: '}[st_] + name)
        S.log(agent, f"{ {'ok': 'OK', 'warn': 'AVVISO', 'fail': 'BOCCIATO'}[st_]} · {name}: {val} (obiettivo {goal})", {'ok': 'ok', 'warn': 'warn', 'fail': 'err'}[st_])
    # sync: every word's first letter vs the word in the voice; keywords vs their word
    worst, lagmax = 0.0, 0.0
    for e in plan['els']:
        if e.get('added'):   # placed by hand in the editor: the user's timing wins
            continue
        if e['kind'] == 'line':
            k = 0
            for ws, wt in zip(e['text'].split(' '), e['words']):
                dlt = e['chars'][k] - wt
                lag = e.get('lag', 0)
                worst = max(worst, abs(dlt - lag) if lag else abs(dlt))
                lagmax = max(lagmax, lag); k += len(ws) + 1
        elif e['kind'] == 'cap':
            worst = max(worst, abs(e['a'] - e['words'][0]))
        else:
            worst = max(worst, abs(e['a'] - e['word']))
    add('ctl_sync', 'Scritte a tempo con la voce', f'scarto max {worst:.2f} s' + (f', ritardo voluto max {lagmax:.2f} s (come nel tuo render)' if lagmax else ''),
        f"±{st['sync_tol']:.2f} s (righe fino a 0,5 s dopo, misurato)", worst <= st['sync_tol'] + 0.03)
    # reading time per block
    blocks = {}
    for e in plan['els']:
        if e.get('added'):
            continue
        bid = e['id'] if e['id'].startswith(('p', 'u')) else e['id'].split('l')[0].split('k')[0]
        t0 = e['chars'][0] if e['kind'] == 'line' else e['a']
        nw = len(e['text'].split()) if e['kind'] in ('line', 'cap') else sum(len(l_.split()) for l_ in e['lines'])
        b = blocks.setdefault(bid, [9e9, 0, 0]); b[0] = min(b[0], t0); b[1] = e['fade'][0]; b[2] += nw
    capstyle = any(e['kind'] == 'cap' for e in plan['els'])
    mb, pw = (0.45, 0.22) if capstyle else (st['min_block'], st['per_word'])
    short = [(k, round(v[1] - v[0], 2)) for k, v in blocks.items() if v[1] - v[0] < max(mb, pw * v[2]) - 1e-6 and v[1] < meta['dur']]
    mn = min((v[1] - v[0] for v in blocks.values()), default=0)
    add('ctl_sync', 'Tempo di lettura', f'minimo {mn:.2f} s' + (f', {len(short)} blocchi corti (la voce va più veloce)' if short else ''),
        ('≥ 0,45 s a didascalia (misurato sui riferimenti)' if capstyle else '≥ 0,8 s a blocco, 0,3 s a parola'), not short,
        warn=bool(short) and mn >= (0.3 if capstyle else 0.6))
    W, H = plan['W'], plan['H']
    bx = boxes(plan, wd)
    bad = face_overlap(plan, shots, cam, fps, bx)
    add('ctl_safe', 'Scritte fuori dalla faccia', f'{len(bad)} sovrapposizioni' + (f' ({bad[0][0]} a {bad[0][1]} s)' if bad else ''), '0', not bad)
    W, H = plan['W'], plan['H']
    mx, my = (0.05 * W, 0.05 * H) if W > H else (0.06 * W, 0.12 * H)
    out_ = [b['id'] for b in bx if b['x0'] < mx - 1 or b['x1'] > W - mx + 1 or b['y0'] < my - 1 or b['y1'] > H - (my if W > H else 0.2 * H) + 1]
    add('ctl_safe', 'Safe zone', 'dentro' if not out_ else f'{len(out_)} scritte fuori', 'dentro', not out_)
    # smooth cuts: the camera must keep its speed through every cut (the user's AE: -0.49 -> -0.60 %/frame)
    cs = cut_smoothness(cam, shots, fps)
    jumps = [c for c in cs if not c['ok']]
    S.s['cut_speed'] = cs
    if cs:
        w_ = max(cs, key=lambda c: c['worst'])
        add('ctl_safe', 'Fluidità dei tagli',
            f"{len(jumps)} salti su {len(cs)} tagli · peggiore a {w_['t']:.2f} s: {w_['what']} {w_['b']:+.2f} → {w_['a']:+.2f} %/fot",
            'stessa velocità ai due lati del taglio (scarto ≤ 40 %, min 0,15 %/fot)', not jumps)
    # motion per second on the output
    mw, mh = (160, 90) if W > H else (90, 160)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', outp, '-vf', f'scale={mw}:{mh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw[:len(raw) // (mw * mh) * mw * mh], np.uint8).reshape(-1, mh, mw).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2))
    per = [float(d[int(i * fps):int((i + 1) * fps)].mean()) for i in range(int(len(d) / fps))]
    still = [i for i, v in enumerate(per) if v < 0.25]
    add('ctl_safe', 'Secondi fermi', f'{len(still)} su {len(per)}', '0', not still)
    # loudness
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', outp, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    add('ctl_audio', 'Volume finale', f'{I:.1f} LUFS, picco {tp:.1f} dB', '−14 LUFS ±1, picco ≤ −1 dB', abs(I + 14) <= 1.0 and tp <= -1.0)
    add('ctl_audio', 'Effetti sotto la voce', 'nessun effetto (non richiesto)', '≥ 6 dB sotto', True)
    info = json.loads(sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', outp]))['streams'][0]
    want4k = not args.preview
    okf = (max(info['width'], info['height']) >= 3840) if want4k else True
    ct = json.loads(sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=color_space,color_range', '-of', 'json', outp]))['streams'][0]
    csp, crg = ct.get('color_space', 'non dichiarato'), ct.get('color_range', 'non dichiarato')
    add('controllo', 'Colori', 'BT.709 dichiarato nel file' if csp == 'bt709' and crg == 'tv' else f'{csp} / {crg}',
        'BT.709: stesso colore su ogni lettore', csp == 'bt709' and crg == 'tv')
    add('controllo', 'Formato', f"{info['width']}×{info['height']} · {info['r_frame_rate'].split('/')[0]} fps", '4K' if want4k else 'anteprima', okf)
    S.s['checks'] = checks
    S.save()
    return checks, bad


def thumbs(outp, times, wd):
    res = []
    for t, label in times:
        jp = os.path.join(wd, f'th_{t:.2f}.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', outp, '-frames:v', '1', '-vf', 'scale=480:-2', '-q:v', '5', jp])
        if os.path.exists(jp):
            res.append({'t': round(t, 2), 'label': label, 'file': jp, 'src': None})  # Claude uploads the jpg as an asset and sets src
    return res


def build_timeline(meta, shots, plan, cam, fps):
    PD = 0.0 if STYLE.get('cam_model') == 'ae' else STYLE['punch']   # default zoom on keywords (none in the measured AE camera)
    tr = [
        {'name': 'Video', 'color': '#7C8794', 'clips': [[s['t0'], s['t1'], f'Inquadratura {i + 1}', 'camera'] for i, s in enumerate(shots)]},
        {'name': 'Scritte', 'color': '#E6E9ED', 'clips': [[e['chars'][0], e['fade'][1] if e['fade'][1] < meta['dur'] else meta['dur'], e['text'], 'grafico'] for e in plan['els'] if e['kind'] == 'line']
                                                          + [[e['a'], min(e['b'], meta['dur']), e['text'], 'grafico'] for e in plan['els'] if e['kind'] == 'cap']},
        {'name': 'Parole chiave', 'color': plan['els'][0].get('color', '#00FE38') if False else None, 'clips': [[e['a'], min(e['fade'][1], meta['dur']), ' '.join(e['lines']), 'grafico'] for e in plan['els'] if e['kind'] == 'kw']},
        {'name': 'Camera', 'color': '#5AA9FF', 'clips': ([[round(shots[0]['t0'] + AE['start'], 3), round(min(shots[0]['t1'], shots[0]['t0'] + AE['start'] + AE['dur']), 3), 'spinta 1,32× → 1,61×', 'camera']] if STYLE.get('cam_model') == 'ae' else [])
         + [[e['a'], min(e['fade'][0] + STYLE['punch_out'], meta['dur']), (f"zoom +{round(e.get('punch', PD) * 100)}%" if e.get('punch', PD) > 0 else 'zoom spento'), 'camera'] for e in plan['els'] if e['kind'] == 'kw' or e.get('iskw')]
         + ([[round(max(0, s_['t1'] - 0.45), 3), round(min(meta['dur'], s_['t1'] + 0.9), 3), 'zoom out sul taglio' if s2 is shots[-1] else 'movimento sul taglio', 'camera']
             for s_, s2 in zip(shots, shots[1:])] if STYLE.get('cut_move', True) else [])},
        {'name': 'Effetti', 'color': '#B59CFF', 'clips': [[e['a'], e['sh'], {'wipe': 'barra neon', 'lightup': 'si accende'}.get(e.get('entry'), 'bagliore') + (' + sweep' if e['sweep'] else ''), 'grafico'] for e in plan['els'] if e['kind'] == 'kw']},
        {'name': 'SFX', 'color': '#FFB547', 'clips': []},
        {'name': 'Voce', 'color': '#2E8B57', 'clips': [[0, meta['dur'], '−14 LUFS', 'mixer']]},
    ]
    kwc = next((e['color'] for e in plan['els'] if e['kind'] == 'kw'), '#00FE38')
    tr[2]['color'] = kwc
    for t in tr:
        t['clips'] = [[round(a, 2), round(b, 2), c, d] for a, b, c, d in t['clips']]
    zoom = [round(c[0], 3) for c in cam[::max(1, int(fps / 10))]]
    return {'dur': meta['dur'], 'tracks': tr, 'zoom': zoom}


def run(args):
    pid = args.project
    S = State(pid, args.name or pid, args)
    wd = os.path.join(WORK, pid)
    keep = {}   # a rerun must not lose the A/B reference; the other links belong to the old render and are made again
    try:
        keep = {k: v for k, v in json.load(open(os.path.join(wd, 'media.json'))).items() if k in ('ref', 'refName')}
    except (OSError, ValueError):
        pass
    shutil.rmtree(wd, ignore_errors=True); os.makedirs(wd, exist_ok=True)
    if keep:
        json.dump(keep, open(os.path.join(wd, 'media.json'), 'w'), ensure_ascii=False)
    fps = 30 if args.preview else 60
    cur_step = None
    try:
        def go(sid, fn, *a):
            nonlocal cur_step
            cur_step = sid
            S.step(sid, 'work'); t = time.time()
            r = fn(*a)
            S.step(sid, 'done', time.time() - t)
            return r
        S.agent('jarvis', 'work', 'Dirigo il lavoro')
        meta = go('ingest', step_ingest, S, args, wd)
        words = go('transcribe', step_transcribe, S, args, wd, meta); S.agent('trascrittore', 'done', f'{len(words)} parole')
        S.agent('tagliatore', 'done', 'Pause lasciate come le hai registrate')
        shots = go('shots', step_shots, S, args, wd, meta)
        S.agent('regista', 'work', 'Regia')
        sty = STYLES[args.style]
        STYLE['cam_model'] = 'ae' if args.style == 'studio-verde' else 'punch'
        if args.style == 'studio-verde':
            blocks = go('direct', step_direct, S, args, words, shots)
            layout = lambda fl=(): step_layout(S, args, meta, shots, blocks, flip=fl)
        else:
            blocks = go('direct', step_direct_caps, S, args, words, shots, sty)
            layout = lambda fl=(): step_layout_caps(S, args, meta, shots, blocks, sty, flip=fl)
        S.agent('regista', 'done', 'Struttura pronta'); S.agent('sceneggiatore', 'done', f'{len(blocks)} blocchi')
        plan = go('layout', layout)
        n = int(meta['dur'] * fps)
        cam = go('camera', cam_curve, meta, shots, plan, n, fps)
        S.log('camera', 'Curva camera del tuo After Effects: spinta 1,32× → 1,61×, zoom fermo nel taglio, zoom out sull\'ultimo taglio a velocità continua.' if STYLE.get('cam_model') == 'ae'
              else 'Curva camera: spinta lenta per inquadratura, punch-in +8% in 0,38 s su ogni parola chiave, ritorno 0,25 s.')
        S.agent('camera', 'done', 'Camera pronta')
        # face-overlap guard before rendering: push text away from the face and re-layout (max 3 tries)
        flips = set()
        best = None
        for k in range(4):
            bad = face_overlap(plan, shots, cam, fps, boxes(plan, wd))
            if best is None or len(bad) < best[0]:
                best = (len(bad), plan, cam)
            if not bad or k == 3:
                break
            S.agent('ctl_safe', 'fail', f'Scritta {bad[0][0]} sulla faccia a {bad[0][1]} s')
            S.log('ctl_safe', f'Bocciato: scritta sulla faccia a {bad[0][1]} s. Torna al Grafico (tentativo {k + 1}).', 'err', tc=bad[0][1])
            flips = set(flips) ^ {(b_[0] if b_[0].startswith('p') else b_[0].split('l')[0].split('k')[0]) for b_ in bad}
            plan = layout(flips)
            cam = cam_curve(meta, shots, plan, n, fps)
        _, plan, cam = best
        if args.edits:   # the user's changes made in the Jarvis editor win over the automatic layout
            n_ed = apply_edits(plan, json.load(open(args.edits)))
            cam = cam_curve(meta, shots, plan, n, fps)
            S.log('grafico', f'Applicate {n_ed} modifiche fatte da te nell\'editor di Jarvis.')
        S.s['timeline'] = build_timeline(meta, shots, plan, cam, fps); S.save()
        S.agent('regista', 'done', 'Struttura approvata'); S.agent('montaggio', 'work', 'In attesa del render')
        go('audio', step_audio, S, wd); S.agent('mixer', 'done', '−14 LUFS'); S.agent('audio', 'done', 'Audio pronto')
        # editor: final plan + camera for the live preview, a light proxy and a filmstrip (as in Premiere)
        plan['cam_style'] = {k: STYLE[k] for k in ('base_zoom', 'base_zoom_v', 'push', 'punch', 'punch_in', 'punch_out')}
        plan['cam_style']['cut_move'] = bool(STYLE.get('cut_move', True)); plan['cam_style']['land'] = meta['w'] >= meta['h']
        plan['cam_style']['model'] = STYLE.get('cam_model', 'punch')
        json.dump(plan, open(os.path.join(wd, 'plan.json'), 'w'))
        json.dump({'fps': fps, 'cam': [c for c in cam[::2]]}, open(os.path.join(wd, 'cam.json'), 'w'))
        json.dump(shots, open(os.path.join(wd, 'shots.json'), 'w'))
        make_proxy(S, wd, meta)
        outp, size = go('render', step_render, S, args, wd, meta, plan, cam, fps)
        S.agent('montaggio', 'done', 'Video unito')
        checks, _ = go('checks', step_checks, S, args, wd, meta, plan, shots, cam, fps, outp, words)
        ok = all(c['ok'] for c in checks)
        S.agent('controllo', 'done' if ok else 'fail', 'Tutto verde' if ok else 'Ci sono controlli rossi')
        def export():
            dst_dir = os.path.join(ROOT, 'video', pid)
            os.makedirs(dst_dir, exist_ok=True)
            dst = os.path.join(dst_dir, f"{pid}-{'anteprima' if args.preview else '4k'}.mp4")
            shutil.copy(outp, dst)
            times = [(e['sh'] + 0.1, ' '.join(e['lines'])) for e in plan['els'] if e['kind'] == 'kw'][:6] or [(meta['dur'] / 2, 'metà')]
            S.s['previews'] = thumbs(dst, times, wd)
            json.dump(plan, open(os.path.join(S.dir, 'plan.json'), 'w'), ensure_ascii=False)
            S.s['output'] = {'path': os.path.relpath(dst, ROOT), 'mb': round(os.path.getsize(dst) / 1e6, 1), 'w': size[0], 'h': size[1], 'fps': fps}
            S.log('jarvis', f"Esportato {os.path.relpath(dst, ROOT)} ({S.s['output']['mb']} MB).")
        go('export', export)
        S.s['project']['status'] = 'pronto' if ok else 'da correggere'
        S.agent('jarvis', 'done', 'Lavoro finito' if ok else 'Finito con controlli rossi')
        S.save()
        print(json.dumps({'ok': ok, 'output': S.s['output']}))
    except Exception as e:
        if cur_step:
            S.step(cur_step, 'fail')
        S.s['project']['status'] = 'errore'
        S.log('jarvis', f'Errore: {e}', 'err')
        S.agent('jarvis', 'fail', 'Errore: guarda il log')
        raise


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('run')
    r.add_argument('--video', required=True); r.add_argument('--project', required=True); r.add_argument('--name')
    r.add_argument('--keywords', default=''); r.add_argument('--color', default='')
    r.add_argument('--style', default='studio-verde', choices=['studio-verde', 'titolo-elegante', 'hormozi', 'neon-titoli'])
    r.add_argument('--sweep', action='store_true'); r.add_argument('--no-sweep', action='store_true'); r.add_argument('--preview', action='store_true')
    r.add_argument('--lang', default='it'); r.add_argument('--fix', default='')
    r.add_argument('--edits', default='', help='file JSON delle modifiche fatte nell\'editor di Jarvis')
    r.add_argument('--side', default='', help='lato delle scritte per inquadratura, es. "sinistra,destra,auto"')
    a = ap.parse_args()
    a.color = a.color or STYLES[a.style]['kw_color']
    if a.style == 'studio-verde' and not a.no_sweep:
        a.sweep = True   # the light sweep is part of the approved Studio verde render
    if a.side:
        SIDES['user'] = [{'sinistra': 'left', 'left': 'left', 'destra': 'right', 'right': 'right'}.get(x.strip().lower(), 'auto') for x in a.side.split(',')]
    if not re.fullmatch(r'#[0-9A-Fa-f]{6}', a.color):
        sys.exit('Colore non valido: usa #RRGGBB')
    os.makedirs(WORK, exist_ok=True)
    run(a)
