import json,subprocess,numpy as np,sys,os,re
L=[l.rstrip('\n').split('|') for l in open('tools/lines.txt') if l.strip() and l[0]!='#']
V={'rahul':('rohan',1.0,1.04),'salim':('pratham',.90,1.05),'maa':('priyamvada',.91,.95),'meera':('priyamvada',1.13,1.05),'m':('pratham',1.04,1.08),'f':('priyamvada',1.0,1.05),'uncle':('rohan',.86,1.0),'aunty':('priyamvada',.87,.92),'guard':('rohan',.90,1.05),
'pm1':('pratham',1.0,1.22),'pm2':('rohan',.92,1.22),'pm3':('pratham',.88,1.2),'pf1':('priyamvada',1.04,1.2),'pf2':('priyamvada',.94,1.2)}
def job(voice):
    import sherpa_onnx as s
    d=f'dl/tts/vits-piper-hi_IN-{voice}-medium';t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=s.OfflineTtsVitsModelConfig(model=f'{d}/hi_IN-{voice}-medium.onnx',tokens=f'{d}/tokens.txt',data_dir=f'{d}/espeak-ng-data',noise_scale=.72,noise_scale_w=.85),num_threads=1)))
    out={}
    for i,(id,sp,hi,en) in enumerate(L):
        v,p,sp_=V[sp]
        if v!=voice: continue
        a=t.generate(hi,sid=0,speed=sp_/p);x=np.array(a.samples,np.float32);sr=22050
        w=np.abs(x)>max(1e-5,.04*(np.abs(x).max() if len(x) else 0));k=np.flatnonzero(w)
        if len(k)<400: print('EMPTY',id,hi,len(x));out[id]=np.zeros(2000,np.float32);continue
        x=x[max(0,k[0]-300):k[-1]+1500]
        n=int(len(x)/p);x=np.interp(np.arange(n)*p,np.arange(len(x)),x).astype(np.float32)   # resample = pitch shift; the speed above cancels the tempo change
        if sp[0]=='p': x=np.tanh(x*3.2/np.abs(x).max())
        x=x/np.sqrt((x**2).mean())*.13;x=np.clip(x,-.98,.98);x[-600:]*=np.linspace(1,0,600);out[id]=x
    return out,sr
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('spawn').Pool(3) as p: R=p.map(job,['pratham','rohan','priyamvada'])
    A={};[A.update(r[0]) for r in R];sr=22050;buf=[];t=0;meta={}
    for id,sp,hi,en in L:
        x=A[id];meta[id]=[sp,round(t/sr,3),round(len(x)/sr,3),en];g=np.zeros(int(sr*.2),np.float32);buf+=[x,g];t+=len(x)+len(g)
    y=np.concatenate(buf);raw=(y*32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','-b:a','56k','game/models/voices.mp3'],input=raw,check=True)
    open('game/js/lines.js','w').write('// Spoken lines: speaker, start and length in models/voices.mp3 (seconds), English subtitle.\nexport const LINES = '+json.dumps(meta,ensure_ascii=False,indent=1).replace('[\n  ','[').replace(',\n  ',', ').replace('\n ]',']')+';\n')
    print(len(L),'lines',t/sr,'s',os.path.getsize('game/models/voices.mp3'))
