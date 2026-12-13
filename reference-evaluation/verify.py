"""Check the archived result files, individual-record totals and explorer data."""
from pathlib import Path
from hashlib import sha256
import csv, json

def insist(test,x):
    if not test:raise ValueError(x)
here=Path(__file__).resolve().parent
def get(name):
    return (here/name).read_text(encoding='utf-8')
def read(name):
    return json.loads(get(name))
obs=read("observations.json")
loads=read("lookups.json")
tables=read("tables.json")
insist(len(obs)==16 and len(loads)==14 and len(tables)==4,'size')
page=get("Explore.html")
src=page.split("const data=",1)[1].split("\nconst get=",1)[0]
a,b=src.split(", loads=",1)
insist(json.loads(a)==obs and json.loads(b)==loads,"explorer")
for name,n in [('ce11',7),('dm6',1870)]:
    aggregates={}
    seen=set()
    with (here/(name+'-by-record.csv')).open(encoding='utf8',newline='') as f:
        for q in csv.DictReader(f):
            k=(name,int(q['w']),int(q['k']),q['orientation'])
            key=(q['record'],k)
            insist(key not in seen and q['assembly']==name,key)
            seen.add(key)
            r=aggregates.setdefault(k,{})
            for j,x in list(q.items())[5:]:
                r[j]=r.get(j,0)+int(x)
    insist(len(aggregates)==8,name)
    for row in obs:
        if row['name']!=name:continue
        agg=aggregates[(name,row['w'],row['k'],row['orientation'])]
        insist(agg=={x:v for x,v in row.items() if x not in ('name','w','k','orientation')},'record totals')
        insist(row['baselineFlags']-row['revisedFlags']==row['stableChanged'],'switches')
        insist(row['publishedBad']<row['baselineBad'],'direction')
    print(name,'reference and reverse-complement counts agree with per-record files')
for line in get('reference.sha256').splitlines():
    h,path=line.split('  ',1)
    insist(sha256((here/path).read_bytes()).hexdigest()==h,path)
print('Result checksums, all aggregated observations, and explorer data agree.')
