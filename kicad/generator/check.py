import json,sys
from sx import parse
t=parse(open(sys.argv[1]).read())
nets={}
comps=set()
for sec in t[1:]:
    if isinstance(sec,list) and sec[0]=='nets':
        for n in sec[1:]:
            name=[k for k in n if isinstance(k,list) and k[0]=='name'][0][1].strip('"')
            nodes={( [a for a in k if isinstance(a,list) and a[0]=='ref'][0][1].strip('"'), [a for a in k if isinstance(a,list) and a[0]=='pin'][0][1].strip('"')) for k in n if isinstance(k,list) and k[0]=='node'}
            nets[name.lstrip('/')]=nodes
    if isinstance(sec,list) and sec[0]=='components':
        for c in sec[1:]: comps.add([k for k in c if isinstance(k,list) and k[0]=='ref'][0][1].strip('"'))
e=json.load(open('expected.json'))
exp={k:{tuple(x) for x in v} for k,v in e['nets'].items()}
ok=True
real=sorted(nets.values(),key=len); 
for k,v in exp.items():
    if v not in nets.values(): ok=False; print('MISSING/DIFF',k,sorted(v),'-> got',[ (n,sorted(s)) for n,s in nets.items() if s&v])
expsets=list(exp.values())
for n,s in nets.items():
    if s not in expsets:
        if len(s)==1 and (list(s)[0][0],list(s)[0][1]) in {tuple(x) for x in e['nc']}: continue
        ok=False; print('UNEXPECTED',n,sorted(s))
print('components',len(comps),'nets in file',len(nets),'expected',len(exp),'RESULT','PASS' if ok else 'FAIL')
