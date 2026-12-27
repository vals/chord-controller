import pcbnew, sys, os, math
from sx import parse
MM=pcbnew.FromMM; OX,OY=150.0,100.0
P=lambda x,z: pcbnew.VECTOR2I(MM(OX+x),MM(OY+z))
X0,X1,Z0,Z1,RAD=-68,68,-37,33,3
net=parse(open('chord-controller.net').read())
def sec(n): return [s for s in net if isinstance(s,list) and s[0]==n][0]
def fld(c,n): 
    r=[k for k in c if isinstance(k,list) and k[0]==n]; return r[0][1].strip('"') if r else None
comps={fld(c,'ref'):c for c in sec('components')[1:]}
board=pcbnew.BOARD()
# outline
def seg(a,b):
    s=pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
def arc(c,a0):
    s=pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetCenter(P(*c)); r=RAD
    s.SetStart(P(c[0]+r*math.cos(math.radians(a0)),c[1]+r*math.sin(math.radians(a0)))); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90,pcbnew.DEGREES_T)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
seg((X0+RAD,Z0),(X1-RAD,Z0)); seg((X1,Z0+RAD),(X1,Z1-RAD)); seg((X1-RAD,Z1),(X0+RAD,Z1)); seg((X0,Z1-RAD),(X0,Z0+RAD))
arc((X1-RAD,Z0+RAD),-90); arc((X1-RAD,Z1-RAD),0); arc((X0+RAD,Z1-RAD),90); arc((X0+RAD,Z0+RAD),180)
# placement table: ref -> (x,z,side,how)
keys={}
for i in range(7): keys[i+1]=(-54+i*18,23)
keys.update({8:(-54,4),9:(-36,4),10:(0,4),11:(18,4),12:(36,4),13:(54,4),14:(8,-16.5),15:(26,-16.5)})
place={}
for n,(x,z) in keys.items():
    place[f'SW{n}']=(x,z,'F',0)
place.update({'R1':(23,-29.5,'B',0),'R2':(23,-33,'B',0),'R3':(40,-23.5,'B',0),'D1':(40,-20.5,'B',0),'R6':(-38,-12.5,'B',0),'R7':(-38,-9.5,'B',0),'C2':(-12.45,-21.5,'B',0),'R4':(45,-23.5,'B',0),'C1':(45,-20.5,'B',0),
 'R5':(-4,-28.5,'B',0),'LED1':(-4,-24,'F',0),
 'H1':(-66,-35,'F',0),'H2':(66,-35,'F',0),'H3':(-66,31,'F',0),'H4':(66,31,'F',0),'H5':(-18,4,'F',0)})
special={'J5','U1','J1','J2','SW16','J3','U2','ENC1','J4','U3'}
fps={}
def load(ref):
    c=comps[ref]; lib,name=fld(c,'footprint').split(':')
    path='chord.pretty' if lib=='chord' else f'/usr/share/kicad/footprints/{lib}.pretty'
    fp=pcbnew.FootprintLoad(path,name); fp.SetReference(ref); fp.SetValue(fld(c,'value')); fp.SetFPID(pcbnew.LIB_ID(lib,name))
    ts=fld(c,'tstamps'); 
    if ts: fp.SetPath(pcbnew.KIID_PATH('/'+ts))
    board.Add(fp); fps[ref]=fp; return fp
def padc(fp,nums=None):
    ps=[p for p in fp.Pads() if (nums is None or p.GetNumber() in nums)]
    return (sum(pcbnew.ToMM(p.GetPosition().x) for p in ps)/len(ps)-OX, sum(pcbnew.ToMM(p.GetPosition().y) for p in ps)/len(ps)-OY)
def put(fp,x,z,side,rot=0):
    fp.SetPosition(P(x,z))
    if side=='B' and fp.GetLayer()==pcbnew.F_Cu: fp.Flip(P(x,z),False)
    fp.SetOrientationDegrees(rot)
def center_on(fp,x,z,nums=None):
    cx,cz=padc(fp,nums); pos=fp.GetPosition(); fp.SetPosition(pcbnew.VECTOR2I(pos.x+MM(x-cx),pos.y+MM(z-cz)))
def orient(fp,x,z,side,pred):
    for r in (0,90,180,270):
        put(fp,x,z,side,r)
        if pred(fp): return r
    raise SystemExit('no orientation for '+fp.GetReference())
for ref in comps:
    fp=load(ref)
    if ref in place:
        x,z,side,rot=place[ref]; put(fp,x,z,side,rot)
        if ref[0] in 'DRCL' and ref!='LED1' or ref=='LED1': center_on(fp,x,z)
py=lambda fp,n: [pcbnew.ToMM(p.GetPosition().y)-OY for p in fp.Pads() if p.GetNumber()==n][0]
px=lambda fp,n: [pcbnew.ToMM(p.GetPosition().x)-OX for p in fp.Pads() if p.GetNumber()==n][0]
# U1: USB toward the rear, body end flush with the rear edge
orient(fps['U1'],-41,Z0+10.54,'B',lambda f: py(f,'28')>Z0+10.54+3 and abs(py(f,'28')-py(f,'29'))<0.1)
# jacks: sleeve pad 3.7 mm in from the rear edge, nose pointing out the back
for ref,x in (('J1',14),('J2',32)): orient(fps[ref],x,Z0+3.7,'B',lambda f: py(f,'R')>py(f,'S')+4); center_on(fps[ref],x,Z0+3.7,{'S'})
# power switch: lever out the back, pin row 2.3 mm in from the edge, common pin at x=-14
def sw_ok(f):
    bb=f.GetBoundingBox(False,False); return pcbnew.ToMM(bb.GetTop())-OY < py(f,'2')-5
orient(fps['SW16'],-14,Z0+2.3,'B',sw_ok); center_on(fps['SW16'],-14,Z0+2.3,{'2'})
# battery connector: pins toward rear, opening toward the front
def jst_ok(f):
    bb=f.GetBoundingBox(False,False); return pcbnew.ToMM(bb.GetBottom())-OY-(-31) > 5 and abs(py(f,'1')-py(f,'2'))<0.1
orient(fps['J3'],-23,-31,'B',jst_ok)
# optocoupler: rows vertical, centred
orient(fps['U2'],45,-30.5,'B',lambda f: abs(px(f,'1')-px(f,'3'))<0.1); center_on(fps['U2'],45,-30.5)
put(fps['ENC1'],56,-16.5,'F',0); center_on(fps['ENC1'],56,-16.5,{'MP'})
orient(fps['J4'],-60,-19.5,'F',lambda f: abs(px(f,'1')-px(f,'4'))<0.1 and py(f,'1')<py(f,'4')); center_on(fps['J4'],-60,-19.5)
orient(fps['J5'],-56.3,-19.5,'F',lambda f: abs(px(f,'1')-px(f,'4'))<0.1 and py(f,'1')<py(f,'4')); center_on(fps['J5'],-56.3,-19.5)
orient(fps['U3'],-15,-12.5,'B',lambda f: abs(py(f,'1')-py(f,'14'))<0.1 and py(f,'1')<py(f,'15')); center_on(fps['U3'],-15,-12.5)
print('U3 pin1 x',px(fps['U3'],'1'),'pin7 x',px(fps['U3'],'7'),'pin21',px(fps['U3'],'21'),py(fps['U3'],'21'))
if px(fps['C2'],'1')>px(fps['C2'],'2'): fps['C2'].SetOrientationDegrees(180); center_on(fps['C2'],-12.45,-21.5)
for ref in ('J1','J2'):
    for g in list(fps[ref].GraphicalItems()):
        if g.GetLayer()==pcbnew.Edge_Cuts: g.SetLayer(pcbnew.Dwgs_User)
# nets
nets={}
for n in sec('nets')[1:]:
    name=fld(n,'name'); ni=pcbnew.NETINFO_ITEM(board,name); board.Add(ni)
    for node in [k for k in n if isinstance(k,list) and k[0]=='node']:
        ref,pin=fld(node,'ref'),fld(node,'pin')
        hit=[p for p in fps[ref].Pads() if p.GetNumber()==pin]
        assert hit,(ref,pin)
        for p in hit: p.SetNet(ni)
# silkscreen labels
def silk(t,x,z,layer=pcbnew.F_SilkS,size=1.0):
    s=pcbnew.PCB_TEXT(board); s.SetText(t); s.SetPosition(P(x,z)); s.SetLayer(layer); s.SetTextSize(pcbnew.VECTOR2I(MM(size),MM(size))); s.SetTextThickness(MM(size*0.15))
    if layer==pcbnew.B_SilkS: s.SetMirrored(True)
    board.Add(s)
names={1:'I',2:'ii',3:'iii',4:'IV',5:'V',6:'vi',7:'vii',8:'Oct-',9:'Oct+',10:'7',11:'sus',12:'add9',13:'flip',14:'Rec',15:'Play'}
for n,(x,z) in keys.items(): silk(names[n],x,z-3.2,size=1.2)
silk('chord controller rev 0.3',-46,-8.5,size=1.2)
for t,x in (('MIDI OUT',14),('MIDI IN',32),('PWR',-14),('BATT',-23)): silk(t,x,-23.2 if t!='BATT' else -21.5,pcbnew.B_SilkS)
for k,(t1,t2) in enumerate((('GND','SDA'),('VCC','SCL'),('SCL','VCC'),('SDA','GND'))):
    silk(t1,-63.9,-23.31+2.54*k,size=0.8); silk(t2,-52.4,-23.31+2.54*k,size=0.8)
# hide reference text of switches on silk clutter: keep defaults
ds=board.GetDesignSettings(); ds.SetCopperLayerCount(2)
pcbnew.SaveBoard('chord-controller.kicad_pcb',board)
print('footprints',len(fps))
for r in ('J5','U3','U1','J1','J2','SW16','J3','U2','ENC1','J4'):
    f=fps[r]; bb=f.GetBoundingBox(False,False); print(r,'rot',f.GetOrientationDegrees(),'bbox',[round(pcbnew.ToMM(v)-o,1) for v,o in ((bb.GetLeft(),OX),(bb.GetTop(),OY),(bb.GetRight(),OX),(bb.GetBottom(),OY))])
