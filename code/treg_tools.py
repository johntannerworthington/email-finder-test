# usage: python3 treg_tools.py filtrat,anymailfinder   (no names = every tool).  CAP=<dollars> stops it. Names ending in _p find personal emails.
import json,os,sys,time,threading,urllib.request,urllib.error,urllib.parse,collections,random
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('people.json')); CAP=float(os.environ.get('CAP','5')); TOK=os.environ['TREG_TOKEN']
RT=collections.Counter()
slug=lambda u:urllib.parse.unquote(u.rstrip('/').split('/in/')[-1].split('/')[0].split('?')[0])
n=lambda a,b,c:(lambda p:{a:p['first'],b:p['last'],c:p['domain']})
PE={'getWorkEmails':False,'getPersonalEmails':True,'getPhoneNumbers':False}
T={ # id, method, body, threads, list price
'crawl4ai':('crawl4ai.people.email.find','GET',lambda p:{'name':p['full_name'],'domain':p['domain']},14,.00099),
'filtrat':('filtrat-finder.people.email.find','POST',lambda p:{'first_name':p['first'],'last_name':p['last'],'domain':p['domain'],'resolve_catchall':True},20,.0045),
'orbisearch':('orbisearch.people.email.find','POST',lambda p:{'first_name':p['first'],'last_name':p['last'],'domain':p['domain'],'timeout':97},14,.0062),
'anymailfinder':('anymailfinder.people.email.find','POST',lambda p:{'full_name':p['full_name'],'domain':p['domain']},12,.0075),
'tomba':('tomba.people.email.find','GET',lambda p:{'full_name':p['full_name'],'domain':p['domain']},15,.0089),
'moltsets':('moltsets.people.email.find.name','POST',lambda p:{'name':p['full_name'],'company_domain':p['domain']},5,.01),
'datalegion_w':('datalegion.people.email.find.work','POST',lambda p:{'full_name':p['full_name'],'company':p['domain']},5,.01),
'dropleads':('dropleads.people.email.find','POST',n('first_name','last_name','company_domain'),12,.018),
'limadata':('limadata.people.email.find.name','POST',lambda p:{'full_name':p['full_name'],'company_domain':p['domain']},8,.02),
'leadsforge':('leadsforge.people.email.find','POST',n('firstName','lastName','companyDomain'),14,.0245),
'airscale':('airscale.people.email.find','POST',lambda p:{'first_name':p['first'],'last_name':p['last'],'domain':p['domain']},30,.0245),
'forager':('forager.people.email.find','POST',n('first_name','last_name','domain'),35,.0667),
'leadocean_p':('leadocean.people.email.find.personal','GET',lambda p:{'linkedin_url':p['li']},6,.005),
'descovo_p':('descovo.people.email.find.personal','POST',lambda p:{'linkedinUrl':p['li'],'enrichmentType':PE},14,.0396),
'fiber_p':('fiber-ai.people.contacts.reveal.personal','POST',lambda p:{'linkedinUrl':p['li'],'enrichmentType':PE,'validateEmails':True},15,.04),
'datalegion_p':('datalegion.people.email.find.personal','POST',lambda p:{'social_url':p['li']},5,.05)}
os.makedirs('out',exist_ok=True); lock=threading.Lock(); DONE={}; stop=threading.Event()
for t in T:
    f=f'out/{t}.jsonl'; DONE[t]={}
    if os.path.exists(f):
        for l in open(f): r=json.loads(l); DONE[t][r['k']]=r
spent=sum(r['cost'] for t in DONE for r in DONE[t].values())/1e6
def req(m,eid,b,key=None):
    u='https://treg.to/call/'+eid; d=None; h={'X-Treg-Token':TOK,'Accept':'application/json','User-Agent':'python','X-Treg-Route-Max-Cost':'0.07'}
    if key: h['Idempotency-Key']=key
    if m=='GET': u+='?'+urllib.parse.urlencode(b)
    else: d=json.dumps(b).encode(); h['Content-Type']='application/json'
    try: r=urllib.request.urlopen(urllib.request.Request(u,method=m,data=d,headers=h),timeout=200); s=r.status
    except urllib.error.HTTPError as e: r=e; s=e.code
    raw=r.read()
    try: j=json.loads(raw)
    except Exception: j={'raw':raw[:300].decode('utf8','replace')}
    return s,j,r.headers
def one(t,p):
    global spent
    if stop.is_set(): return
    eid,m,b,_,_=T[t]; key=f't1-{t}-{p["k"].replace("|","-")}'; cost=0
    for a in range(9):
        if stop.is_set(): return
        try: s,j,h=req(m,eid,b(p),key)
        except Exception as e: s,j,h=0,{'exc':type(e).__name__},{}
        if s==402 and a<8: RT[t,s]+=1; time.sleep(25+random.random()*10); continue
        if s in(429,503,502,504,524,409,0,500):
            RT[t,s]+=1; time.sleep(min(60,float(h.get('Retry-After') or 0) or 2*1.7**a)+random.random()); continue
        break
    cost=int(h.get('X-Treg-Cost-Micro') or 0)
    if t=='forager' and s in(200,202) and j.get('job_id'):
        jid=j['job_id']
        for _ in range(150):
            time.sleep(5)
            try: s2,j2,h2=req('GET','forager.people.email.find.get',{'job_id':jid})
            except Exception: continue
            if s2==200 and j2.get('status') in('completed','failed'):
                s,j=s2,j2
                cost=66700 if j2.get('emails') else 0
                break
    r=dict(k=p['k'],s=s,cost=cost,call=h.get('X-Treg-Call-Id'),state=h.get('X-Treg-Result-State'),j=j)
    with lock:
        DONE[t][p['k']]=r; open(f'out/{t}.jsonl','a').write(json.dumps(r)+'\n'); spent+=cost/1e6
        if s==402 or spent>CAP: stop.set(); print('STOP',t,s,round(spent,2),str(j)[:200],flush=True)
def tool(t,S):
    S=[p for p in S if (p['li'] or not t.endswith('_p')) and (p['k'] not in DONE[t] or DONE[t][p['k']]['s'] in(0,202,402,429,500,502,503,504,524,409))]
    with ThreadPoolExecutor(T[t][3]) as e: list(e.map(lambda p:one(t,p),S))
    R=DONE[t].values(); print(t,len(R),dict(collections.Counter(r['s'] for r in R)),'$%.2f'%(sum(r['cost'] for r in R)/1e6),'total $%.2f'%spent,flush=True)
if __name__=='__main__':
    S=P
    only=sys.argv[1].split(',') if len(sys.argv)>1 else list(T)
    th=[threading.Thread(target=tool,args=(t,S if not t.endswith('_p') else [p for p in S if p['li']])) for t in only]; [x.start() for x in th]
    while any(x.is_alive() for x in th):
        time.sleep(2 if len(S)<50 else 30)
        if len(S)>50: print(time.strftime('%H:%M'),'$%.2f'%spent,{t:len(DONE[t]) for t in T},dict(RT),flush=True)
    print('END $%.2f'%spent)
