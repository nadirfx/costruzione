# Forced alignment: exact start/end of every spoken word (MMS_FA), written back to parole.json
import json,re,unicodedata,wave,numpy as np,torch,torchaudio,scipy.signal as sg,sys
B=torchaudio.pipelines.MMS_FA;M=B.get_model();tok=B.get_tokenizer();al=B.get_aligner()
w=wave.open('voce/voce.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
y=torch.from_numpy(sg.resample_poly(x,1,3).astype(np.float32))[None]
W=json.load(open('voce/parole.json'))
say={'2027':'duemilaventisette','3.600.000':'tremilioniseicentomila','799':'settecentonovantanove','670':'seicentosettanta','3':'tre','1':'uno','f80':'effeottanta','ai':'eiai'}
if len(sys.argv)>1: say['ai']=sys.argv[1]
def n(t):
    t=re.sub(r"[^\w'.]",'',t).strip('.').lower();t=say.get(t,t);t=unicodedata.normalize('NFD',t);return re.sub(r"[^a-z']",'',t).replace("'",'')
T=[n(k[2]) for k in W]
with torch.inference_mode(): em,_=M(y)
sp=al(em[0],tok(T));r=y.shape[1]/em.shape[1]/16000
o=[]
for k,s in zip(W,sp):
    sc=float(sum(q.score*(q.end-q.start) for q in s)/sum(q.end-q.start for q in s));o.append([round(s[0].start*r,3),round(s[-1].end*r,3),k[2]]+k[3:]);print(f'{k[2]}@{o[-1][0]:.2f}'+('' if sc>.35 else f'(? {sc:.2f})'),end=' ')
json.dump(o,open('voce/parole_esatte.json','w'),ensure_ascii=False)
