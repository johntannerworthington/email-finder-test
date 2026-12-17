import json,re
EM=re.compile(r'^[^@\s]+@[^@\s]+\.[a-z]{2,}$',re.I)
def ems(t,r):
    j=r['j']; o=[]
    if r['s']!=200: return o
    def a(x):
        if isinstance(x,str) and EM.match(x.strip()): o.append(x.strip().lower())
    try:
        if t=='crawl4ai': a((j['data'].get('email') or {}).get('value'))
        elif t=='tomba': a(j['data'].get('email'))
        elif t=='moltsets': 
            x=j.get('results'); [a(i.get('email')) for i in (x if isinstance(x,list) else [x or {}])]
        elif t.startswith('datalegion'):
            for m in j.get('matches') or []:
                q=m['person']
                if t=='datalegion_w': a(q.get('work_email'))
                for e in q.get('emails') or []: a(e.get('address') if isinstance(e,dict) else e)
        elif t=='forager':
            for e in j.get('emails') or []: a(e.get('email') if isinstance(e,dict) else e)
        elif t=='leadocean_p': [a(e.get('email')) for e in j.get('data') or []]
        elif t=='descovo_p': [a(e['email']) for e in j['data']['profile'].get('emails') or []]
        elif t=='fiber_p': [a(e['email']) for e in j['output']['profile'].get('emails') or []]
        elif t=='anymailfinder': a(j.get('email') or j.get('valid_email'))
        else: a(j.get('email'))
    except (KeyError,TypeError,AttributeError) as e: r['err']=repr(e)
    return list(dict.fromkeys(o))
