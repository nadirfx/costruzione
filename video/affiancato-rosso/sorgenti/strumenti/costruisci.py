"""Builds the right half in front of the user: camera, then effects, then one caption at a time, one save each.
usage: costruisci.py <final scenes folder> <live project folder> [seconds between saves]   (0 = only list the steps)"""
import glob, json, os, re, sys, time
def passi(d):
    P = []
    for f in sorted(glob.glob(d + '/*.js')):
        s = open(f, encoding='utf8').read(); n = os.path.basename(f); nome = re.search(r"nome:'([^']*)'", s).group(1)
        i = s.index('\n mov'); j = s.index('\n d(t){'); k = s.index('\n sopra(t){'); testa, mov, dis, sop = s[:i], s[i:j], s[j:k], s[k:]
        while re.search(r'\n //[^\n]*$', testa): mov = testa[testa.rindex('\n //'):] + mov; testa = testa[:testa.rindex('\n //')]
        R = sop.split('\n'); W = [q for q, r in enumerate(R) if re.match(r'\s*(T|KW)\(t,', r)]; vuota = '\n d(t){\n  FILMATO()\n }'
        ora = lambda q: float(re.search(r'\[?(\d+\.\d+)', R[q].split("',", 1)[1].split(',', 2)[2]).group(1))
        P.append((n, nome, None, testa + ',' * (not testa.endswith(',')) + vuota + '}'))
        P.append((n, nome, 'Camera: zoom e spostamento', testa + mov + vuota + '}'))
        senza = lambda tieni: '\n'.join(r for q, r in enumerate(R) if q not in W or q in tieni)
        P.append((n, nome, 'Effetto: ' + nome, testa + mov + dis + senza([])))
        su = []
        for q in sorted(W, key=ora):
            su.append(q); m = re.search(r"\b(T|KW)\(t,'([^']*)'", R[q]); P.append((n, nome, ('Parola chiave: ' if m.group(1) == 'KW' else 'Scritta: ') + m.group(2), testa + mov + dis + senza(su)))
        assert P[-1][3] == s, n
    return P
def scrivi(p, s):
    with open(p + '.tmp', 'w', encoding='utf8') as f: f.write(s)
    os.replace(p + '.tmp', p)
if __name__ == '__main__':
    P = passi(sys.argv[1]); d = sys.argv[2]; s = float(sys.argv[3]) if len(sys.argv) > 3 else 5
    G = [p for p in P if p[2]]
    if not s: print(len(G)); [print(p[0], p[2]) for p in G]; sys.exit()
    for i, (f, n, nota, c) in enumerate(G):
        scrivi(d + '/diretta.json', json.dumps({'nota': f'{nota} ({i + 1}/{len(G)})', 'chi': f}, ensure_ascii=False)); scrivi(f'{d}/scene/{f}', c)
        print(time.strftime('%H:%M:%S'), i + 1, f, nota, flush=True); time.sleep(s)
