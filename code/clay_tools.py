# the tools we ran through Clay. Needs the Clay command line tool, signed in.
# usage: python3 clay_tools.py build work   |   python3 clay_tools.py run work 5   (first 5 people)   |   CCAP=<credits> stops it. "personal" works the same way
import json,subprocess,os,sys,time,concurrent.futures as cf
C=os.path.expanduser('~/.local/bin/clay'); PK=json.load(open('clay_actions.json')); D_='clay/'
def clay(*a):
    for i in range(5):
        r=subprocess.run([C,*a],capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout)
        if 'approval_required' in r.stderr or 'validation' in r.stderr: break
        time.sleep(3*(i+1))
    print('ERR',a[:4],r.stderr[:700]); return {}
F,D,A,B='{{full_name}}','{{domain}}','{{first_name}}','{{last_name}}'; U,N='{{linkedin}}','{{company}}'
P={'findymail':('findymail-find-work-email',dict(full_name=F,company_domain=D)),'hunter':('find-email-v2',dict(full_name=F,domain=D)),
'prospeo':('prospeo-find-work-email-v2',dict(full_name=F,company_domain=D,include_catch_all=True)),'kitt':('kitt-find-work-email',dict(fullName=F,domain=D)),
'datagma':('datagma-find-work-email-v3',dict(full_name=F,company_domain=D)),'icypeas':('icypeas-find-email-v2',dict(fullname=F,domain=D)),
'leadmagic':('leadmagic-find-work-email',dict(name=F,domain=D,includeCatchAll=True)),'enrow':('enrow-find-work-email',dict(name=F,domain=D)),
'dropcontact':('dropcontact-find-work-email',dict(full_name=F,website=D)),'wiza':('wiza-find-work-email',dict(full_name=F,domain=D)),
'fullenrich':('fullenrich-find-work-email',dict(full_name=F,domain=D)),'bettercontact':('bettercontact-find-work-email',dict(name=F,domain=D)),
'snov':('snov-email-finder',dict(fullName=F,domain=D)),'surfe':('surfe-find-email',dict(full_name=F,company_domain=D)),
'zeliq':('zeliq-find-email',dict(full_name=F,company_domain=D)),'smarte':('smarte-find-work-email',dict(full_name=F,company_url=D)),
'lunar':('lunar-find-work-email',dict(full_name=F,domain=D)),'openmart':('openmart-enrich-and-verify-person-email',dict(full_name=F,domain=D)),
'pipecorn':('pipecorn-find-work-email',dict(firstname=A,lastname=B,domain=D)),'enrichcrm':('enrich-crm-find-work-email',dict(fullName=F,domain=D))}
Q={'wiza':('wiza-find-personal-email',dict(profile_url=U)),'aviato':('aviato-find-personal-email',dict(linkedin_url=U)),'forager':('forager-find-personal-email',dict(linkedin_url=U)),
'pdl':('pdl-find-personal-email',dict(socialMediaProfile=U)),'leadmagic':('leadmagic-find-personal-email',dict(profile_url=U)),'contactout':('contactout-find-personal-email-from-linkedin',dict(linkedin_url=U)),
'limadata':('limadata-find-personal-email',dict(professionalProfileURL=U)),'rb2b':('rb2b-linkedin-to-best-personal-email',dict(linkedin_url=U)),'bytemine':('bytemine-enrich-person',dict(linkedinUrl=U,requirePersonalEmail=True)),
'minerva':('minerva-enrich-person-v2',dict(linkedin_url=U)),'wiza_name':('wiza-find-personal-email',dict(full_name=F,domain=D)),'pdl_name':('pdl-find-personal-email',dict(name=F,companyName=N))}
KEYS=['full_name','first_name','last_name','domain','company','linkedin']
def build(kind):
    S=P if kind=='work' else {k:v for k,v in Q.items() if not k.endswith('_name')}
    w=clay('workflows','create','--name','Email finder test: '+kind)['id']
    t=clay('workflows','triggers','create',w,'--input',json.dumps(dict(triggerType='manual',inputSchema=dict(type='object',properties={k:dict(type='string') for k in KEYS},required=['full_name','domain']))))
    tn=t.get('workflowNodeId') or clay('workflows','triggers','get',t['resourceId'])['workflowNodeId']
    c=clay('workflows','nodes','create',w,'--input',json.dumps(dict(nodeType='code',name='Inputs',incomingEdges=[dict(sourceNode=tn)],inputSchema={k:dict(type='string',sourceNodeId=tn,sourcePath='$.'+k) for k in KEYS},outputSchema={k:dict(type='string',description=k) for k in KEYS},code="def handler(context):\n    return {k: context.get_input(k) for k in %r}\n"%KEYS)))['nodeId']
    ids={}
    for n,(k,m) in S.items():
        r=clay('workflows','nodes','create',w,'--input',json.dumps(dict(nodeType='tool',name=n,onFailure='continue_empty',incomingEdges=[dict(sourceNode=c)],inputSchema=dict(type='object',properties={q:dict(type='string',sourceNodeId=c,sourcePath='$.'+q) for q in KEYS}),tools=[dict(toolType='clay_action',actionKey=k,actionPackageId=PK[k],inputMappingConfig={a:(dict(type='static',value=v) if v is True else dict(type='reference',expression=v)) for a,v in m.items()})])))
        ids[n]=r.get('nodeId'); print(n,'ok' if ids[n] else 'failed')
    os.makedirs(D_,exist_ok=True); json.dump(dict(w=w,ids=ids),open(D_+kind+'.json','w'))
def run(kind,n):
    W=json.load(open(D_+kind+'.json')); S=[p for p in json.load(open('people.json')) if kind=='work' or p['li']][:n]; rf=D_+kind+'_runs.json'; R=json.load(open(rf)) if os.path.exists(rf) else {}
    fn=lambda i:f'{D_}{kind}_{i}.json'; done=lambda i:os.path.exists(fn(i)) and json.load(open(fn(i))).get('status') in('completed','failed')
    def get(i):
        if not done(i):
            j=clay('workflows','runs','get',R[i],'--verbose')
            if 'nodes' in j: json.dump(j,open(fn(i),'w'))
        return done(i)
    start=lambda p:(p['id'],clay('workflows','runs','test',W['w'],'--inputs',json.dumps(dict(full_name=p['full_name'],first_name=p['first'],last_name=p['last'],domain=p['domain'],company=p['company'],linkedin=p['li'])) ))
    b0=clay('credits','balance')['balance']; todo=[p for p in S if p['id'] not in R]
    with cf.ThreadPoolExecutor(6) as ex:
        for k in range(0,len(todo)+1,30):
            for i,r in ex.map(start,todo[k:k+30]):
                if 'runId' in r: R[i]=r['runId']
            json.dump(R,open(rf,'w'))
            for _ in range(40):
                if all(ex.map(get,list(R))): break
                time.sleep(15)
            sp=b0-clay('credits','balance')['balance']; print(len(R),'started, credits used',round(sp,1),flush=True)
            if sp>float(os.environ.get('CCAP','500')): print('STOP'); break
if __name__=='__main__': build(sys.argv[2]) if sys.argv[1]=='build' else run(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None)
