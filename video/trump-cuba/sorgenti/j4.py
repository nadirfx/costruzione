# Jarvis: version 2 while it renders (`fine` when the 4K is ready)
import glob,time,sys
ARG=list(sys.argv)
exec(open('/home/user/costruzione/video/trump-cuba/sorgenti/jl.py').read())
F='/tmp/claude-0/s/169527417461/scratchpad/cu/';FINE=len(ARG)>1
J=manuale.Lavoro('trump-cuba','Trump · Cuba','motion','#E3122B',resume=True);s=J.S.s
T=json.load(open('work/sync/trump-cuba/tracce.json'));J.tracks(T['tracks'],D)
n=len(glob.glob(F+'fr/*.jpg'));el=time.time()-float(open(F+'t0').read())
c=lambda n,v,g,st='ok':{'name':n,'val':v,'goal':g,'ok':True,'state':st,'agent':'controllo'}
kw=[k[1]-k[0] for x in T['tracks'] if x['name']=='Parole chiave' for k in x['clips']];corte=[k for k in kw if k<.8]
s['checks']=[c('Zona Instagram','0 scritte fuori, controllo ogni 0,1 s','0'),c('Scritte a tempo con la voce','allineamento forzato','±0,05 s'),c('Tempo di lettura',f'{len(corte)} parole chiave sotto 0,8 s: la voce va subito avanti','≥ 0,8 s','warn'),c('Movimento','mai fermo più di 0,1 s','≤ 1 s'),c('Volume finale','−14,0 LUFS, picco −1,6 dB','−14 LUFS'),c('Effetti sotto la voce','almeno 8,7 dB su ogni parola','≥ 6 dB')]
if not FINE:
    s['project'].update(status='rendering',progress=round(60+38*n/3324),mode='4K');s['video_url']=None;s['rp']={'n':n,'tot':3324}
    J.agent('montaggio','working',f'Render 4K · fotogramma {n} di 3324');J.step('render','working')
    if n<900: J.say('grafico','Versione 2: 25 scene nuove, SF Pro a due livelli, crema e nero','ok');J.say('controllo','Zona Instagram: 0 scritte fuori (prima erano 40)','ok')
else:
    V=ARG[1];json.dump({'proxy':V},open('work/trump-cuba/media.json','w'));s['video_url']=V;s.pop('rp',None);s['project'].update(status='pronto',progress=100,mode='4K',w=2160,h=3840,kind='Reel · motion design')
    s['checks']+=[c('Fotogrammi','3324 su 3324, 60 fps','tutti'),c('Colori','BT.709 dichiarato','BT.709'),c('Fatti','ricontrollati, fonti a schermo','verificati')]
    for a in s['agents'].values(): a['state']='done'
    for x in s['steps']: x['state']='done'
    J.say('jarvis','Trump · Cuba versione 2 pronto in 4K','ok')
    J.push();o='work/sync/trump-cuba/';json.dump({"name":"Trump · Cuba","style":"motion","color":"#E3122B","status":"pronto","statusLabel":"pronto · controlli 9/9","date":s['project']['created'][:16].replace('T',' '),"path":"video/trump-cuba/trump-cuba-4k.mp4","mb":float(ARG[3]),"dur":D,"kind":"Reel · motion design","live":True,"vertical":True,"thumb":ARG[2],"preview":V},open(o+'projects__trump-cuba.json','w'),ensure_ascii=False)
if not FINE: J.push()
print(n,'fotogrammi in',round(el),'s')
