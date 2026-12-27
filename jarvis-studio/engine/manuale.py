#!/usr/bin/env python3
"""Show a hand-made edit (not run by jarvis.py) in Jarvis, step by step, with the same documents as the engine.

    J = manuale.Lavoro('ferrari-voce', 'Ferrari · con la tua voce', 'filo-rosso', '#D3122B', kind='Reel · faceless')
    J.step('transcribe', 'done'); J.words(words); J.tracks([...]); J.say('mixer', 'Voce pulita'); J.push()
push() writes the documents in work/sync/<id>/, ready for db_write_files.
"""
import json, os, sys, types
sys.argv = sys.argv[:1]
import jarvis, sync


class Lavoro:
    def __init__(self, pid, name, style, color, kind=None, dur=None, src='', resume=False):
        a = types.SimpleNamespace(style=style, color=color, sweep=False, video=src, preview=False)
        self.pid, self.wd = pid, os.path.join(jarvis.WORK, pid)
        os.makedirs(self.wd, exist_ok=True)
        p = os.path.join(jarvis.PROJECTS, pid, 'state.json')
        old = json.load(open(p)) if resume and os.path.exists(p) else None
        self.S = jarvis.State(pid, name, a)
        if old:
            self.S.s = old
        self.S.s['project'].update({k: v for k, v in dict(kind=kind, dur=dur).items() if v})
        self.S.save()

    def step(self, sid, state):
        self.S.step(sid, state)

    def progress(self, v):
        self.S.s['project']['progress'] = v; self.S.save()

    def agent(self, a, state, doing):
        self.S.agent(a, state, doing)

    def say(self, a, msg, level='info', tc=None):
        self.S.log(a, msg, level, tc)

    def words(self, W, dur):
        self.S.s['transcript'] = {'dur': dur, 'words': W}; self.S.save()

    def tracks(self, tr, dur):
        self.S.s['timeline'] = {'dur': dur, 'tracks': tr}; self.S.save()

    def live(self, src, t):
        json.dump({'src': src, 't': t}, open(os.path.join(self.wd, 'live_src.json'), 'w'))

    def push(self):
        out = os.path.join(jarvis.WORK, 'sync', self.pid)
        os.makedirs(out, exist_ok=True)
        for k, v in sync.build(self.pid).items():
            json.dump(v, open(os.path.join(out, k.replace('/', '__') + '.json'), 'w'), ensure_ascii=False)
        print(out, sorted(os.listdir(out)))
