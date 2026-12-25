import json,sys,urllib.request,os,concurrent.futures as c
C={m['slug']:m for m in json.load(open('dl/rx/catalog.json'))}
def get(u,f):
    if os.path.exists(f): return
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'});open(f,'wb').write(urllib.request.urlopen(r,timeout=60).read())
def one(s):
    m=C[s]
    try:
        if '-i' in sys.argv: get(m['imageUrl'],f'dl/mint/{s}.webp')
        else: get(m['glbUrl'],f'dl/mint/{s}.glb')
        return s,m['glbBytes'],m['dimensionsMeters'],m['description'][:160]
    except Exception as e: return s,repr(e)[:200]
with c.ThreadPoolExecutor(6) as p:
    for r in p.map(one,[a for a in sys.argv[1:] if a!='-i']): print(*r)
