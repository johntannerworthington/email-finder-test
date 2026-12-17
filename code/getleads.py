import json,os,sys,time,urllib.request,urllib.error
P=json.load(open('people.json')); K=os.environ['GETLEADS_API_KEY']
def post(path,b=None):
    r=urllib.request.Request('https://app.getleads.io/api/v1'+path,method='POST' if b else 'GET',data=json.dumps(b).encode() if b else None,headers={'Authorization':'Bearer '+K,'Content-Type':'application/json','Accept':'application/json','User-Agent':'python'})
    for a in range(6):
        try: x=urllib.request.urlopen(r,timeout=180); return x.status,json.load(x)
        except urllib.error.HTTPError as e:
            t=e.read()[:400].decode('utf8','replace')
            if e.code in(429,502,503): time.sleep(10*(a+1)); continue
            return e.code,t
    return 0,'gave up'
def run(m,S):
    f=f'out_gl/{m}.json'; os.makedirs('out_gl',exist_ok=True); D=json.load(open(f)) if os.path.exists(f) else {}
    S=[p for p in S if p['k'] not in D and (m=='w' or p['li'])]
    for i in range(0,len(S),50):
        B=S[i:i+50]
        it=[{'first_name':p['first'],'last_name':p['last'],'email_domain':p['domain']} for p in B] if m=='w' else [{'linkedin_url':p['li']} for p in B]
        s,j=post('/enrich/from-person' if m=='w' else '/enrich/from-linkedin',{'items':it})
        if s!=200: print(m,s,str(j)[:400]); return
        R=j['results']
        if len(R)!=len(B): print('LEN',len(R),len(B)); json.dump(j,open(f'out_gl/odd_{m}_{i}.json','w')); return
        for p,r in zip(B,R): D[p['k']]=r
        json.dump(D,open(f,'w')); print(m,len(D),'matched',sum(bool(x.get('success')) for x in D.values()),'left',j.get('creditsRemaining'),flush=True)
if __name__=='__main__':
    for m in('w','p'): run(m,P)
