# your own list -> people.json.  usage: python3 make_people.py people.example.csv
# columns: first_name,last_name,website,linkedin (linkedin is only needed for personal emails). Optional: full_name, company
import csv,json,sys
P=[]
for i,r in enumerate(csv.DictReader(open(sys.argv[1]))):
    d=r['website'].lower().split('://')[-1].split('/')[0].removeprefix('www.'); f,l=r['first_name'].strip(),r['last_name'].strip()
    if f and l and d: P.append(dict(k=f'p{i}|{d}',id=f'p{i}',first=f,last=l,full_name=(r.get('full_name') or '').strip() or f'{f} {l}',domain=d,company=r.get('company') or d,li=(r.get('linkedin') or '').strip()))
json.dump(P,open('people.json','w'),indent=0); print(len(P),'people')
