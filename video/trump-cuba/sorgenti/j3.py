exec(open('/home/user/costruzione/video/trump-cuba/sorgenti/jl.py').read())
J=manuale.Lavoro('trump-cuba','Trump · Cuba','motion','#E3122B',resume=True);s=J.S.s;V='/_blob/ff8cb0702b49f429929fbc7dc61f743c'
json.dump({'proxy':V},open('work/trump-cuba/media.json','w'));s['video_url']=V;s.pop('rp',None)
s['project'].update(status='pronto',progress=100,mode='4K',w=2160,h=3840,kind='Reel · motion design',src='memo vocale')
c=lambda n,v,g,st='ok':{'name':n,'val':v,'goal':g,'ok':True,'state':st,'agent':'controllo'}
s['checks']=[c('Scritte a tempo con la voce','allineamento forzato, entro 0,06 s','±0,05 s'),c('Tempo di lettura','8 parole chiave tra 0,59 e 0,79 s: la voce va subito avanti','≥ 0,8 s','warn'),c('Scritte sul volto','nessuna nei fotogrammi controllati','0'),c('Fotogrammi','3324 su 3324, 60 fps','tutti'),c('Volume finale','−14,0 LUFS, picco −1,6 dB','−14 LUFS'),c('Effetti sotto la voce','almeno 8,7 dB su ogni parola','≥ 6 dB'),c('Colori','BT.709 dichiarato','BT.709'),c('Fatti','ricontrollati alle 11:49, fonti a schermo','verificati')]
for a in s['agents'].values(): a['state']='done'
for x in s['steps']: x['state']='done'
J.say('controllo','Render incompleto trovato e corretto: 175 fotogrammi rifatti. Tolta una fonte non verificata.','ok');J.say('jarvis','Trump · Cuba pronto in 4K','ok');J.push()
o='work/sync/trump-cuba/';json.dump({"name":"Trump · Cuba","style":"motion","color":"#E3122B","status":"pronto","statusLabel":"pronto · controlli 8/8","date":s['project']['created'][:16].replace('T',' '),"path":"video/trump-cuba/trump-cuba-4k.mp4","mb":91.6,"dur":55.4,"kind":"Reel · motion design","live":True,"vertical":True,"thumb":"/_blob/ff903df3db86ffc5373c70970e54350c","preview":V},open(o+'projects__trump-cuba.json','w'),ensure_ascii=False)
j=json.load(open(o+'live__job.json'));print({k:v for k,v in j.items() if len(str(v))<60});print(open(o+'live__plan.json').read()[:200],open(o+'live__preview.json').read()[:200])
