# collect every email, check it with BounceBan, rank the tools.  usage: python3 score.py
import json,os,re,glob,time,collections,urllib.request
from emails_in_answers import ems,EM
P={p['k']:p for p in json.load(open('people.json'))}; BYID={p['id']:p for p in P.values()}; O=collections.defaultdict(dict)
FREE=set('gmail.com yahoo.com hotmail.com outlook.com aol.com icloud.com me.com mac.com msn.com live.com comcast.net att.net sbcglobal.net bellsouth.net verizon.net cox.net charter.net ymail.com rocketmail.com protonmail.com earthlink.net'.split())
def walk(j):   # every email address anywhere in an answer
    if isinstance(j,dict): return [e for v in j.values() for e in walk(v)]
    if isinstance(j,list): return [e for v in j for e in walk(v)]
    return [j.strip().lower()] if isinstance(j,str) and EM.match(j.strip()) else []
for f in glob.glob('out/*.jsonl'):
    for l in open(f): r=json.loads(l); t=f[4:-6]; O[t][r['k']]=ems(t,r)
for m in('w','p'):
    if os.path.exists(f'out_gl/{m}.json'):
        for k,r in json.load(open(f'out_gl/{m}.json')).items(): O['getleads'+('_p' if m=='p' else '')][k]=walk(r)
if os.path.exists('out_direct.json'):
    for k,v in json.load(open('out_direct.json')).items(): t,q=k.split('|',1); O[t][q]=walk([j for _,j in v])
for kind in('work','personal'):
    for f in glob.glob(f'clay/{kind}_p*.json'):
        i=f.split('_')[-1][:-5]; N=json.load(open(f)).get('nodes') or []; N=N.values() if isinstance(N,dict) else N
        for n in N:
            nm=n.get('name') or n.get('nodeName')
            if nm and nm not in('Inputs','Manual'): O[nm+('_p' if kind=='personal' else '')][BYID[i]['k']]=walk(n.get('output') or n.get('outputs') or n.get('result'))
for t,D in O.items():   # work: at the company's own domain. personal: at a personal mail provider
    for k,L in D.items(): D[k]=[e for e in dict.fromkeys(L) if (e.split('@')[1] in FREE if t.endswith('_p') else e.split('@')[1]==P[k]['domain'])]
def call(m,path,body=None):
    r=urllib.request.Request('https://api.bounceban.com/v1'+path,method=m,data=json.dumps(body).encode() if body else None,headers={'Authorization':os.environ['BOUNCEBAN_API_KEY'],'Content-Type':'application/json','Accept':'application/json','User-Agent':'python'})
    return json.load(urllib.request.urlopen(r,timeout=60))
BB=json.load(open('bb.json')) if os.path.exists('bb.json') else {}; todo=sorted({e for D in O.values() for L in D.values() for e in L}-set(BB))
for i in range(0,len(todo),2000):
    t=call('POST','/verify/bulk',{'emails':todo[i:i+2000]})['id']
    while call('GET','/verify/bulk/status?id='+t).get('status')!='finished': time.sleep(6)
    cur=''
    while True:
        j=call('GET','/verify/bulk/dump?id='+t+'&page_size=1000'+('&cursor='+cur if cur else ''))
        for x in j.get('items') or []: BB[x['email'].lower()]=x.get('result')
        if not j.get('items') or not j.get('cursor') or j['cursor']==cur: break
        cur=j['cursor']
    json.dump(BB,open('bb.json','w'))
print('tool'.ljust(16),'people found','people tried','would bounce',sep=' | ')
for t,D in sorted(O.items(),key=lambda z:-sum(any(BB.get(e) in('deliverable','risky') for e in L) for L in z[1].values())):
    E=[e for L in D.values() for e in L]; print(t.ljust(16),sum(any(BB.get(e) in('deliverable','risky') for e in L) for L in D.values()),len(D),f"{sum(BB.get(e)=='undeliverable' for e in E)} of {len(E)}",sep=' | ')
