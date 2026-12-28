# Jarvis: `jarvis_blu.py <pct> <agent> <message>` while working, `jarvis_blu.py fine <video> <thumb> <mb>` at the end
import sys,os,json,time
A=sys.argv[1:];QUI=os.path.dirname(os.path.abspath(__file__));ENG=os.path.join(QUI,'../../../jarvis-studio/engine');os.chdir(ENG);sys.path.insert(0,'.');import manuale
D=15.9;ID='awareness-blu';p=f'../projects/{ID}/state.json';J=manuale.Lavoro(ID,'Awareness · Studio blu','studio-blu','#2BA6FF',kind='Reel · parlato + motion 3D',dur=D,resume=os.path.exists(p));s=J.S.s;out=f'work/sync/{ID}/'
W=json.load(open(QUI+'/voce/parole.json'));J.words([w for w in W],D)
if os.path.exists(out+'tracce.json'):J.tracks(json.load(open(out+'tracce.json'))['tracks'],D)
json.dump({'proxy':'/_blob/dc2131a5e607271d27f1f468f3ee9a83'},open(f'work/{ID}/media.json','w'))
c=lambda n,v,g,st='ok':{'name':n,'val':v,'goal':g,'ok':True,'state':st,'agent':'controllo'}
if os.path.exists(QUI+'/controlli.json'):s['checks']=[c(*k) for k in json.load(open(QUI+'/controlli.json'))]
if A[0]!='fine':
    n=int(A[0]);s['project'].update(status='rendering',progress=n,mode='4K',w=2160,h=3840);s['video_url']=None;J.agent(A[1],'working',A[2]);J.say(A[1],A[2])
    for i,x in enumerate(s['steps']):x['state']='done' if i<n*len(s['steps'])/100-1 else 'working' if i<n*len(s['steps'])/100 else 'todo'
    J.push()
else:
    V=A[1];json.dump({'proxy':V},open(f'work/{ID}/media.json','w'));s['video_url']=V;s.pop('rp',None);s['project'].update(status='pronto',progress=100)
    for a in s['agents'].values():a['state']='done'
    for x in s['steps']:x['state']='done'
    J.say('jarvis','Awareness · Studio blu pronto in 4K','ok');J.push()
    json.dump({"name":"Awareness · Studio blu","style":"studio-blu","color":"#2BA6FF","status":"pronto","statusLabel":f"pronto · controlli {len(s['checks'])}/{len(s['checks'])}","date":s['project']['created'][:16].replace('T',' '),"path":"video/awareness-blu/awareness-blu-4k.mp4","mb":float(A[3]),"dur":D,"kind":"Reel · parlato + motion 3D","live":True,"vertical":True,"thumb":A[2],"preview":V},open(out+'projects__awareness-blu.json','w'),ensure_ascii=False)
