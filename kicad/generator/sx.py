import re
def parse(text):
    tok=re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+'); stack=[[]]
    for m in tok.finditer(text):
        t=m.group()
        if t=='(': stack.append([])
        elif t==')': l=stack.pop(); stack[-1].append(l)
        else: stack[-1].append(t)
    return stack[0][0]
def dump(x,ind=0):
    if isinstance(x,str): return x
    if all(isinstance(i,str) for i in x): return '('+' '.join(x)+')'
    return '('+x[0]+''.join(('\n'+'  '*(ind+1)+dump(i,ind+1)) if not isinstance(i,str) else ' '+i for i in x[1:])+'\n'+'  '*ind+')'
def getsym(lib,name):
    t=parse(open(f'/usr/share/kicad/symbols/{lib}.kicad_sym').read())
    for s in t[1:]:
        if isinstance(s,list) and s[0]=='symbol' and s[1]==f'"{name}"': return s
    raise KeyError(name)
def pins(sym):
    out={}
    def walk(n):
        for c in n:
            if isinstance(c,list):
                if c[0]=='pin':
                    at=[k for k in c if isinstance(k,list) and k[0]=='at'][0]
                    nm=[k for k in c if isinstance(k,list) and k[0]=='name'][0][1].strip('"')
                    nu=[k for k in c if isinstance(k,list) and k[0]=='number'][0][1].strip('"')
                    out[nu]=(nm,float(at[1]),float(at[2]),int(float(at[3])) if len(at)>3 else 0)
                else: walk(c)
    walk(sym); return out
if __name__=='__main__':
    for lib,n in [('Device','R'),('Device','C'),('Device','D'),('Device','LED'),('Switch','SW_Push'),('Switch','SW_SPDT'),('Isolator','H11L1'),('Connector_Audio','AudioJack4'),('Device','RotaryEncoder_Switch'),('Connector_Generic','Conn_01x02'),('Connector_Generic','Conn_01x04')]:
        s=getsym(lib,n); print(lib,n,[k for k in s if isinstance(k,list) and k[0]=='extends'],pins(s))
