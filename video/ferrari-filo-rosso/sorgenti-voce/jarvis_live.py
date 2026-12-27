# Publishes the state of this hand-made edit for Jarvis (run from here; then db_write_files)
import sys,json,os
E='/home/user/costruzione/jarvis-studio/engine';H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,E);os.chdir(E)
import manuale
D=48.6;SC=json.load(open(H+'/scene.json'));EV=json.load(open(H+'/events.json'))
def tracks():
    sc=[];li=[];kw=[];fx=[];sn=[]
    for i,s in enumerate(SC):
        sc.append([s['t'],s['end'],f"Scena {i+1}"+(' · nero' if s['dark'] else ''),'camera'])
        for it in s['items']:
            e=round(s['end']-.1,2)
            if it.get('lead'): li.append([it['wt'][0] if it['wt'][0]>0 else 0,e,it['lead'],'grafico'])
            if it.get('sub'): li.append([it['at'],e,it['sub'],'grafico'])
            if it.get('kw') or it.get('count'): kw.append([max(0,it['at']),e,it.get('kw') or it['count'],'grafico'])
            for p,t in zip(it.get('pills') or it.get('chips') or [],it.get('pt') or it.get('ct') or []): li.append([t,e,p,'grafico'])
            if it.get('com'): kw.append([it['at'],e,'commenta AI','grafico'])
    N={'kw':'colpo','count':'contatore','mot':'colpo grave','prod':'whoosh','bar':'barra','stairs':'gradini','pill':'tic','chip':'pop','x3':'esplosione','com':'tasti'}
    for e in EV:
        if e[0]=='scene': 
            if e[1]>0.1: fx.append([round(e[1]-.43,2),round(e[1]+.2,2),'filo rosso','faceless']);sn.append([round(e[1]-.45,2),round(e[1]+.15,2),'whoosh','sound'])
        else: sn.append([max(0,e[1]),max(0,e[1])+.35,N[e[0]],'sound'])
    return [{'name':'Video','color':'#7C8794','clips':sc},{'name':'Scritte','color':'#E6E9ED','clips':li},{'name':'Parole chiave','color':'#D3122B','clips':kw},
            {'name':'Effetti','color':'#B39DFF','clips':fx},{'name':'Suoni','color':'#FFB547','clips':sorted(sn)},{'name':'Voce','color':'#34E27A','clips':[[0,48.3,'Voce pulita','mixer']]}]
J=manuale.Lavoro('ferrari-voce','Ferrari · con la tua voce','filo-rosso','#D3122B',resume=True)
