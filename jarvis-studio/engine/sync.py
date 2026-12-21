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
STYLE_NAMES = {'studio-verde': 'Studio verde', 'titolo-elegante': 'Titolo elegante', 'hormozi': 'Hormozi', 'neon-titoli': 'Neon titoli'}
SN = {'wait': 'idle', 'work': 'working', 'done': 'done', 'fail': 'error'}
STATUS = {'al lavoro': 'working', 'pronto': 'done', 'da correggere': 'done', 'errore': 'error'}


def build(pid):
    st = json.load(open(os.path.join(HERE, '..', 'projects', pid, 'state.json')))
    p = st['project']
    docs = {}
    docs['live/job'] = {
        'v': 2, 'id': pid, 'title': p['name'], 'style': p['style'], 'styleName': STYLE_NAMES.get(p['style'], p['style']),
        'color': p['color'], 'mode': p.get('mode'), 'dur': p.get('dur'), 'status': STATUS.get(p['status'], 'working'),
        'progress': p.get('progress', 0), 'steps': st['steps'], 'now': st.get('now') or {}, 'output': st.get('output') or {},
    }
    docs['live/agents'] = {'map': {a: {'status': SN.get(v['state'], 'idle'), 'task': v['doing']} for a, v in st['agents'].items()}}
    docs['live/log'] = {'entries': [{'t': e['t'], 'a': e['agent'], 'who': e['who'], 'm': e['msg'], 'lv': e.get('level', 'info'),
                                     **({'tc': e['tc']} if 'tc' in e else {})} for e in st['log'][:60]]}
    tr = st.get('transcript') or {}
    docs['live/transcript'] = {'dur': tr.get('dur', 0), 'words': [list(w) for w in tr.get('words', [])][:1500]}
    tl = st.get('timeline') or {}
    docs['live/timeline'] = {'dur': tl.get('dur', 0), 'tracks': tl.get('tracks', [])}
    docs['live/checks'] = {'items': [{'n': c['name'], 'v': c['val'], 'goal': c['goal'], 'st': c.get('state', 'ok' if c['ok'] else 'fail')}
                                     for c in st.get('checks', [])]}
    docs['live/preview'] = {'frames': [{'t': f['t'], 'label': f['label'], 'src': f['src']} for f in st.get('previews', [])[:6] if f.get('src')],
                            'video': st.get('video_url')}
    ok = sum(1 for c in st.get('checks', []) if c.get('state', 'ok') != 'fail')
    out = st.get('output') or {}
    docs[f'projects/{pid}'] = {'name': p['name'], 'style': p['style'], 'color': p['color'], 'status': p['status'],
                               'statusLabel': p['status'] + (f" · controlli {ok}/{len(st['checks'])}" if st.get('checks') else ''),
                               'date': p['created'].replace('T', ' ')[:16], 'path': out.get('path'), 'mb': out.get('mb')}
    return docs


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
