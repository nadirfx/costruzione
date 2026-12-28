exec(open('/home/user/costruzione/video/trump-cuba/sorgenti/jl.py').read())
J=manuale.Lavoro('trump-cuba','Trump · Cuba','motion','#E3122B',resume=True)
json.dump({'proxy':'/_blob/94cdc60d10cb357d3c91bc4f1e26121f'},open('work/trump-cuba/media.json','w'))
J.tracks(json.load(open(H+'/tracce.json')),D);J.live('/_blob/bbfbae4ef87c33776af79868062bacbe',1.83)
for s in ('direct','layout','camera','audio'):
    try: J.step(s,'done')
    except Exception as e: print(s,e)
J.agent('camera','done','Movimenti continui tra le scene');J.agent('grafico','done','Scritte Anton a tempo con la voce');J.agent('mixer','done','Mix -14 LUFS');J.agent('regista','done','16 scene montate sulla voce');J.agent('faceless','done','Mappa 3D, F-35, 32 bombe, fabbrica');J.agent('sound','done','Suoni registrati, voce sempre sopra di 8,7 dB')
J.say('montaggio','Guida TRUMP, descrizione e ManyChat pronti. Il 4K cresce.','ok');J.step('render','work');J.agent('montaggio','work','4K a 60 fps, 3324 fotogrammi');J.S.s['rp']={'ph':'video','k':len(os.listdir('/tmp/claude-0/s/169527417461/scratchpad/cu/fr')),'n':3324,'t0':int(open('/tmp/claude-0/s/169527417461/scratchpad/cu/t0').read())};J.progress(70);J.push()
