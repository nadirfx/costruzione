#!/usr/bin/env python3
"""Run one edit on the user's Mac and publish its state for the Jarvis app, about 4 times a second.

Usage: lavora.py <id>   (the job is <BASE>/lavori/<id>.json, written by the app)
BASE defaults to ~/JarvisMotore (JARVIS_BASE overrides it). Files written for the app:
  live/stato.json     {"id", "running", "docs": the same documents sync.py makes, with "mac:<path>?<version>" media}
  live/progetti.json  the projects made on this Mac
The app asks to stop by creating live/ferma. The finished 4K is copied to ~/Documents/Jarvis (JARVIS_OUT overrides it).
"""
import json, os, re, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(ENGINE, '..', '..'))
sys.path.insert(0, ENGINE)
import sync  # noqa: E402

BASE = os.environ.get('JARVIS_BASE') or os.path.expanduser('~/JarvisMotore')
OUT = os.environ.get('JARVIS_OUT') or os.path.expanduser('~/Documents/Jarvis')
LIVE = os.path.join(BASE, 'live')
STYLES = ('studio-verde', 'titolo-elegante', 'hormozi', 'neon-titoli')


def put(name, obj):
    p = os.path.join(LIVE, name)
    with open(p + '.tmp', 'w') as f:
        json.dump(obj, f, ensure_ascii=False)
    os.replace(p + '.tmp', p)


def media(p):
    return f'mac:{p}?{os.stat(p).st_mtime_ns // 1000000}' if p and os.path.exists(p) and os.path.getsize(p) else None


def docs_for(pid, lite, final):
    """sync.py's documents, with the media read from this disk instead of the uploaded assets."""
    d = sync.build(pid)
    wd = os.path.join(ENGINE, 'work', pid)
    st = json.load(open(os.path.join(ENGINE, '..', 'projects', pid, 'state.json')))
    plan = d['live/plan']
    proxy = media(os.path.join(wd, 'proxy.mp4')) if plan.get('strip') else None   # strip.json is written after the proxy is complete
    plan.update(proxy=proxy, stripSrc=media(os.path.join(wd, 'strip.jpg')) if proxy else None)
    frames = [{'t': f['t'], 'label': f['label'], 'src': media(f.get('file'))} for f in st.get('previews', [])[:6]]
    d['live/preview'] = {'frames': [f for f in frames if f['src']], 'video': media(lite), 'live': None}
    lf = (st.get('live_frames') or [None])[-1]
    if lf and st['project'].get('status') == 'al lavoro' and not d['live/preview']['video']:
        d['live/preview']['live'] = {'src': media(lf['file']), 't': lf['t']}
    pr = d[f'projects/{pid}']
    pr.update(mac=True, live=False, finalPath=final, thumb=next((f['src'] for f in frames if f['src']), None), preview=proxy)
    d['live/job'].update(mac=True, finalPath=final)
    return d


def main(pid):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,60}', pid):
        sys.exit('id non valido')
    os.makedirs(LIVE, exist_ok=True)
    job = json.load(open(os.path.join(BASE, 'lavori', pid + '.json')))
    if job.get('style') not in STYLES:
        sys.exit('stile non ancora nel motore: ' + str(job.get('style')))
    lock = os.path.join(LIVE, 'attivo.pid')
    try:
        os.kill(int(open(lock).read()), 0)
        sys.exit('un montaggio è già in corso')
    except (OSError, ValueError):
        pass
    # leave the app's process tree: closing the Jarvis window must not stop a render
    sys.stdout.flush()
    if os.fork():
        os._exit(0)
    os.setsid()
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit('chiuso dal sistema'))
    with open(lock, 'w') as f:
        f.write(str(os.getpid()))
    stop = os.path.join(LIVE, 'ferma')
    if os.path.exists(stop):
        os.remove(stop)
    sp = os.path.join(ENGINE, '..', 'projects', pid, 'state.json')
    if os.path.exists(sp):
        os.remove(sp)
    cmd = [sys.executable, os.path.join(ENGINE, 'jarvis.py'), 'run', '--video', job['video'], '--project', pid, '--name', job['name'],
           '--style', job['style'], '--color', job.get('color') or '', '--keywords', job.get('keywords') or '', '--fix', job.get('fix') or '']
    if shutil.which('caffeinate'):   # the Mac must not sleep during a render
        cmd = ['caffeinate', '-i'] + cmd
    if job.get('sweep'):
        cmd.append('--sweep')
    if job.get('preview'):
        cmd.append('--preview')
    if job.get('edits'):
        ef = os.path.join(BASE, 'lavori', pid + '.modifiche.json')
        json.dump(job['edits'], open(ef, 'w'), ensure_ascii=False)
        cmd += ['--edits', ef]
    os.makedirs(os.path.join(BASE, 'log'), exist_ok=True)
    log = open(os.path.join(BASE, 'log', pid + '.txt'), 'w')
    env = dict(os.environ, JARVIS_LIVE_EVERY='6', PYTHONUNBUFFERED='1')
    p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    put('stato.json', {'id': pid, 'running': True, 'docs': None})
    last, stopped, error = None, False, None
    try:
        while True:
            done = p.poll() is not None
            if os.path.exists(stop) and not done:
                stopped = True
                os.killpg(p.pid, signal.SIGTERM)
                p.wait()
                continue
            try:
                m = os.stat(sp).st_mtime_ns
                if m != last or done:
                    put('stato.json', {'id': pid, 'running': True, 'docs': docs_for(pid, None, None)})
                    last = m
            except (OSError, ValueError, KeyError):
                pass   # the engine is still writing its first state
            if done:
                break
            time.sleep(0.25)
        st = json.load(open(sp)) if os.path.exists(sp) else None
        lite = final = None
        if stopped and st:
            st['project']['status'] = 'errore'
            for x in st['steps']:
                if x['state'] == 'work':
                    x['state'] = 'fail'
            st['now'] = {'agent': 'jarvis', 'who': 'JARVIS', 'msg': 'Montaggio fermato da te.'}
            json.dump(st, open(sp, 'w'), ensure_ascii=False)
            error = 'Montaggio fermato.'
        elif p.returncode != 0 or not st or not (st.get('output') or {}).get('path'):
            tail = open(log.name, errors='replace').read().strip().splitlines()
            error = tail[-1][:300] if tail else 'Il motore si è fermato senza spiegazioni.'
        else:
            src = os.path.join(ROOT, st['output']['path'])
            os.makedirs(OUT, exist_ok=True)
            final = os.path.join(OUT, os.path.basename(src))
            if os.path.exists(final):   # never lose an earlier delivery
                os.replace(final, os.path.join(OUT, time.strftime('%Y%m%d-%H%M%S-') + os.path.basename(src)))
            shutil.copy2(src, final)
            lite = os.path.join(ENGINE, 'work', pid, 'finale_monitor.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', "scale='min(1920,iw)':-2", '-c:v', 'libx264', '-preset', 'veryfast',
                            '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', lite], check=True)
        docs = docs_for(pid, lite, final) if st else None
        put('stato.json', {'id': pid, 'running': False, 'error': error, 'docs': docs})
        if final:
            pf = os.path.join(LIVE, 'progetti.json')
            L = json.load(open(pf)) if os.path.exists(pf) else []
            put('progetti.json', [dict(docs[f'projects/{pid}'], id=pid)] + [x for x in L if x.get('id') != pid])
    except BaseException as e:
        put('stato.json', {'id': pid, 'running': False, 'error': str(e)[:300], 'docs': None})
        raise
    finally:
        if p.poll() is None:
            os.killpg(p.pid, signal.SIGTERM)
        os.remove(lock)
        if os.path.exists(stop):
            os.remove(stop)


if __name__ == '__main__':
    main(sys.argv[1])
