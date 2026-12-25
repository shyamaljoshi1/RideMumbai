import json,os,sys,urllib.request as u,concurrent.futures as cf
def g(url):
    return u.urlopen(u.Request(url,headers={'User-Agent':'curl/8'}),timeout=100).read()
def one(a):
    n,_,r=a.partition(':');r=r or '1k'
    j=json.loads(g(f'https://api.polyhaven.com/files/{n}'))['gltf'][r]['gltf'];L=[(j['url'],n+'.gltf',j['size'])]+[(v['url'],k,v['size']) for k,v in j['include'].items()]
    if '-n' in sys.argv: return n,sum(x[2] for x in L)>>20,[(x[1],x[2]>>10) for x in L]
    d=f'dl/ph/{n}'
    for url,k,s in L:
        p=os.path.normpath(f'{d}/{k}');assert p.startswith(d+'/')
        if os.path.exists(p) and os.path.getsize(p)==s: continue
        os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(g(url))
    return n,sum(x[2] for x in L)>>20
with cf.ThreadPoolExecutor(6) as e:
    for r in e.map(one,[a for a in sys.argv[1:] if a!='-n']): print(*r)
