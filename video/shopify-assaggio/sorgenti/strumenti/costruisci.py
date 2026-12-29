"""Builds the film in front of the user: one layer (effect or caption) per save.
usage: costruisci.py <final scenes folder> <live project folder> [seconds between saves]   (0 = only list the steps)"""
import glob, json, os, sys, time
def passi(d):
    P = []
    for f in sorted(glob.glob(d + '/*.js')):
        s = open(f, encoding='utf8').read(); i = s.index('strati:[') + 8; j = s.rindex('\n]}'); B = s[i:j].split('\n // + ')[1:]; assert s[:i] + ''.join('\n // + ' + b for b in B) + s[j:] == s, f
        for k in range(len(B)): P.append((os.path.basename(f), B[k].split('\n')[0], s[:i] + ''.join('\n // + ' + b for b in B[:k + 1]) + s[j:]))
    return P
def vuote(d): return {os.path.basename(f): (lambda s: s[:s.index('strati:[') + 8] + s[s.rindex('\n]}'):])(open(f, encoding='utf8').read()) for f in sorted(glob.glob(d + '/*.js'))}
def scrivi(p, s):
    with open(p + '.tmp', 'w', encoding='utf8') as f: f.write(s)
    os.replace(p + '.tmp', p)
if __name__ == '__main__':
    P = passi(sys.argv[1]); d = sys.argv[2]; s = float(sys.argv[3]) if len(sys.argv) > 3 else 5
    if not s: print(len(P)); [print(*p[:2]) for p in P]; sys.exit()
    for i, (f, nota, c) in enumerate(P):
        scrivi(d + '/diretta.json', json.dumps({'nota': f'{nota} ({i + 1}/{len(P)})', 'chi': f}, ensure_ascii=False)); scrivi(f'{d}/scene/{f}', c)
        print(time.strftime('%H:%M:%S'), i + 1, f, nota, flush=True); time.sleep(s)
