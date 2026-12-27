"""Simple 2-layer grid router for the chord controller board (replaces an external autorouter).
Reads chord-controller.kicad_pcb (placed, unrouted), writes it back with tracks, vias and GND zones."""
import pcbnew, numpy as np, heapq, math, sys, time
MM=pcbnew.FromMM; TM=pcbnew.ToMM
OX,OY=150.0,100.0; X0,X1,Z0,Z1,RAD=-68,68,-37,33,3
G=0.25; TW=0.25; CL=0.2; VIA_D=0.6; VIA_DR=0.3
W=int(round((X1-X0)/G))+1; H=int(round((Z1-Z0)/G))+1
SRC=sys.argv[1] if len(sys.argv)>1 else 'chord-controller.kicad_pcb'
DST=sys.argv[2] if len(sys.argv)>2 else SRC
board=pcbnew.LoadBoard(SRC)
for t in list(board.GetTracks()): board.Remove(t)
for z in list(board.Zones()): board.Remove(z)
FREE,BLOCK=-1,-2
own=np.full((2,H,W),FREE,dtype=np.int32)
novia=np.zeros((H,W),dtype=bool)
ci=lambda x:(x-X0)/G; cj=lambda z:(z-Z0)/G
def mark(l,sl,mask,net):
    a=own[l][sl]
    if net==BLOCK: a[mask]=BLOCK; return
    a[mask&(a!=FREE)&(a!=net)]=BLOCK
    a[mask&(a==FREE)]=net
def rect(l,x0,z0,x1,z1,net):
    i0=max(0,math.ceil(ci(x0)-1e-6)); i1=min(W-1,math.floor(ci(x1)+1e-6)); j0=max(0,math.ceil(cj(z0)-1e-6)); j1=min(H-1,math.floor(cj(z1)+1e-6))
    if i1<i0 or j1<j0: return
    sl=(slice(j0,j1+1),slice(i0,i1+1)); mark(l,sl,np.ones((j1-j0+1,i1-i0+1),bool),net)
def disk(l,x,z,r,net):
    i0=max(0,math.ceil(ci(x-r))); i1=min(W-1,math.floor(ci(x+r))); j0=max(0,math.ceil(cj(z-r))); j1=min(H-1,math.floor(cj(z+r)))
    if i1<i0 or j1<j0: return
    jj,ii=np.mgrid[j0:j1+1,i0:i1+1]; m=((ii*G+X0-x)**2+(jj*G+Z0-z)**2)<=r*r+1e-9
    mark(l,(slice(j0,j1+1),slice(i0,i1+1)),m,net)
# ---- board edge keep-out
EDGE=0.6+TW/2
jj,ii=np.mgrid[0:H,0:W]; xx=ii*G+X0; zz=jj*G+Z0
edge=(xx<X0+EDGE)|(xx>X1-EDGE)|(zz<Z0+EDGE)|(zz>Z1-EDGE)
for cx,cz,sx,sz in ((X0+RAD,Z0+RAD,-1,-1),(X1-RAD,Z0+RAD,1,-1),(X0+RAD,Z1-RAD,-1,1),(X1-RAD,Z1-RAD,1,1)):
    edge|=((xx-cx)*sx>0)&((zz-cz)*sz>0)&(((xx-cx)**2+(zz-cz)**2)>(RAD-EDGE)**2)
own[:,edge]=BLOCK
# ---- pads
netid={}; netname={}
def nid(name):
    if name not in netid: netid[name]=len(netid); netname[netid[name]]=name
    return netid[name]
terms={}   # net -> list of terminals; terminal = dict(pos, layers, bbox)
PADM=CL+TW/2+0.05
for fp in board.GetFootprints():
    ref=fp.GetReference()
    for p in fp.Pads():
        x=TM(p.GetPosition().x)-OX; z=TM(p.GetPosition().y)-OY
        bb=p.GetBoundingBox(); bx0,bz0,bx1,bz1=TM(bb.GetLeft())-OX,TM(bb.GetTop())-OY,TM(bb.GetRight())-OX,TM(bb.GetBottom())-OY
        ls=[l for l,L in ((0,pcbnew.F_Cu),(1,pcbnew.B_Cu)) if p.IsOnLayer(L)]
        name=p.GetNetname(); n=nid(name) if name else BLOCK
        dr=TM(p.GetDrillSize().x); drz=TM(p.GetDrillSize().y)
        circ=p.GetShape()==pcbnew.PAD_SHAPE_CIRCLE
        for l in ls:
            if circ: disk(l,x,z,(bx1-bx0)/2+PADM,n)
            else: rect(l,bx0-PADM,bz0-PADM,bx1+PADM,bz1+PADM,n)
        if dr>0:
            hr=max(dr,drz)/2+0.25+TW/2+0.05
            if ref.startswith('H'): hr=2.5
            for l in (0,1):
                if l not in ls: disk(l,x,z,hr,BLOCK)
                elif ref.startswith('H'): disk(l,x,z,hr,BLOCK)
        # no vias on or right next to any pad
        i0=max(0,math.floor(ci(bx0-0.6))); i1=min(W-1,math.ceil(ci(bx1+0.6))); j0=max(0,math.floor(cj(bz0-0.6))); j1=min(H-1,math.ceil(cj(bz1+0.6)))
        novia[j0:j1+1,i0:i1+1]=True
        if name and ls:
            terms.setdefault(n,[]).append(dict(ref=ref,num=p.GetNumber(),pos=(x,z),layers=ls,bbox=(bx0,bz0,bx1,bz1)))
# ---- extra keep-outs given on the command line as x0,z0,x1,z1,layer
KEEP=[]
def start_nodes(t,n):
    x,z=t['pos']; out=[]
    for l in t['layers']:
        best=None
        for dj in range(-3,4):
            for di in range(-3,4):
                i=int(round(ci(x)))+di; j=int(round(cj(z)))+dj
                if not(0<=i<W and 0<=j<H): continue
                px,pz=i*G+X0,j*G+Z0; bx0,bz0,bx1,bz1=t['bbox']
                if not(bx0+TW/2-1e-6<=px<=bx1-TW/2+1e-6 and bz0+TW/2-1e-6<=pz<=bz1-TW/2+1e-6): continue
                if own[l,j,i] not in (FREE,n): continue
                d=(px-x)**2+(pz-z)**2
                if best is None or d<best[0]: best=(d,(l,j,i))
        if best: out.append(best[1])
    assert out,('no start cell',t['ref'],t['num'])
    return out
DIRS=[(1,0,1.0),(-1,0,1.0),(0,1,1.0),(0,-1,1.0),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
VIACOST=30.0
LCOST=(1.25,1.0)   # prefer the back layer, where nearly all pads are
def via_ok(j,i,n):
    if novia[j,i] or j<2 or i<2 or j>H-3 or i>W-3: return False
    a=own[:,j-1:j+2,i-1:i+2]
    return bool(((a==FREE)|(a==n)).all())
def search(n,sources,targets,want_layer=None):
    dist={}; prev={}; pq=[]
    for s in sources: dist[s]=0.0; heapq.heappush(pq,(0.0,s,(0,0)))
    tset=set(targets)
    while pq:
        d,u,ud=heapq.heappop(pq)
        if d>dist.get(u,1e18)+1e-9: continue
        if u in tset or (want_layer is not None and u[0]==want_layer):
            path=[u]
            while u in prev: u=prev[u]; path.append(u)
            return path[::-1]
        l,j,i=u
        for di,dj,c in DIRS:
            a,b=j+dj,i+di
            if not(0<=a<H and 0<=b<W): continue
            o=own[l,a,b]
            if o!=FREE and o!=n: continue
            if di and dj:
                o1=own[l,j,b]; o2=own[l,a,i]
                if (o1!=FREE and o1!=n) or (o2!=FREE and o2!=n): continue
            nd=d+c*LCOST[l]+(0.0 if (di,dj)==ud else 0.15)
            v=(l,a,b)
            if nd<dist.get(v,1e18)-1e-9: dist[v]=nd; prev[v]=u; heapq.heappush(pq,(nd,v,(di,dj)))
        v=(1-l,j,i)
        if via_ok(j,i,n):
            nd=d+VIACOST
            if nd<dist.get(v,1e18)-1e-9: dist[v]=nd; prev[v]=u; heapq.heappush(pq,(nd,v,(0,0)))
    return None
tracks=[]; vias=[]; failed=[]
def commit(n,path):
    for k,(l,j,i) in enumerate(path):
        x,z=i*G+X0,j*G+Z0
        if k and path[k-1][0]!=l:
            vias.append((n,x,z));
            for L in (0,1): disk(L,x,z,VIA_D/2+CL+TW/2+0.12,n)
            novia[max(0,j-4):j+5,max(0,i-4):i+5]=True
        disk(l,x,z,TW+CL+0.1,n)
    # unit segments; merged after pruning
    for k in range(len(path)-1):
        l,j,i=path[k]; l2,j2,i2=path[k+1]
        if l2==l: tracks.append((n,l,i*G+X0,j*G+Z0,i2*G+X0,j2*G+Z0))
SKIP=set(a for a in sys.argv[3:] )
ORDER_MODE=1
def ORD(n):
    nm=netname[n]; u3=any(t['ref']=='U3' for t in terms[n])
    return (0 if (nm.startswith('/MIDI') or nm.startswith('/VBAT') or nm=='/LED_A') else 1 if (u3 and nm.startswith('/KEY')) else 2 if nm in ('/SDA','/SCL','/EXP_INT','/+3V3') else 3)
GNDN=[n for n in terms if netname[n].endswith('GND')][0]
order=sorted([n for n in terms if len(terms[n])>1 and netname[n] not in SKIP and n!=GNDN],key=lambda n:(ORD(n),len(terms[n])))
t0=time.time()
# local connections made first: decoupling capacitor straight onto the chip's supply pins
def term(n,ref,num): return [t for t in terms[n] if t['ref']==ref and t['num']==num][0]
PRE=[('/+3V3','U3','9','C2','1'),('/GND','U3','10','C2','2')]
DONE=set()
for nm,ra,pa,rb,pb in PRE:
    n=netid[nm]; A=term(n,ra,pa); B=term(n,rb,pb); sa=start_nodes(A,n); sb=start_nodes(B,n)
    for t,sns in ((A,sa),(B,sb)):
        x,z=t['pos']; l,j,i=sns[0]
        if abs(i*G+X0-x)+abs(j*G+Z0-z)>0.01: tracks.append((n,l,x,z,i*G+X0,j*G+Z0))
    p=search(n,sa,sb)
    if p is None: print('preroute failed',nm); continue
    commit(n,p); terms[n]=[t for t in terms[n] if t is not A]; DONE.add((ra,pa))
# reserve an escape stub for every connected pad of the fine-pitch chip so neighbours cannot wall it in
ESC={}
u3=[f for f in board.GetFootprints() if f.GetReference()=='U3'][0]; uz=TM(u3.GetPosition().y)-OY
def fanout(t,n,sgn,length,want_via):
    (l,j,i),=start_nodes(t,n)
    path=[(l,j+sgn*k,i) for k in range(0,length+1)]
    if not all(own[l,a,b_] in (FREE,n) for l,a,b_ in path): print('no escape',t['ref'],t['num']); return
    x,z=t['pos']; tracks.append((n,l,x,z,i*G+X0,j*G+Z0))
    if want_via and via_ok(path[-1][1],path[-1][2],n): path=path+[(1-l,path[-1][1],path[-1][2])]
    elif want_via: print('no fanout via',t['ref'],t['num'])
    commit(n,path); ESC[id(t)]=path
k=0
for n in order+[GNDN]:
    for t in sorted(terms[n],key=lambda t:t['pos'][0]):
        if t['ref']=='C2': fanout(t,n,-1,7,True)
        if t['ref']!='U3' or (t['ref'],t['num']) in DONE: continue
        rear=t['pos'][1]<uz
        pin=int(t['num'])
        fanout(t,n,-1 if rear else 1,(10 if pin%2 else 15) if rear else 10,rear)
def route_net(n):
    ts=terms[n]
    # start from the terminal nearest the centroid
    cx=sum(t['pos'][0] for t in ts)/len(ts); cz=sum(t['pos'][1] for t in ts)/len(ts)
    ts=sorted(ts,key=lambda t:(t['pos'][0]-cx)**2+(t['pos'][1]-cz)**2)
    sn={id(t):start_nodes(t,n) for t in ts}
    for t in ts:
        x,z=t['pos']
        for (l,j,i) in sn[id(t)]:
            px,pz=i*G+X0,j*G+Z0
            if abs(px-x)+abs(pz-z)>0.01: tracks.append((n,l,x,z,px,pz))
    for t in ts:
        if id(t) in ESC: sn[id(t)]=sn[id(t)]+ESC[id(t)]
    tree=set(sn[id(ts[0])]); todo=ts[1:]
    while todo:
        tmap={}
        for t in todo:
            for s in sn[id(t)]: tmap[s]=t
        path=search(n,tree,list(tmap))
        if path is None:
            failed.append((netname[n],[(t['ref'],t['num']) for t in todo])); break
        t=tmap[path[-1]]; commit(n,path); tree.update(path); tree.update(sn[id(t)]); todo=[q for q in todo if q is not t]
    print(f'{netname[n]:16s} pads {len(ts)} t={time.time()-t0:.0f}s',flush=True)
for n in order: route_net(n)
# GND: every surface-mount ground pad on the back gets a short track to a via into the front ground plane
for t in terms[GNDN]:
    if t['layers']!=[1]: continue
    src=start_nodes(t,GNDN)
    x,z=t['pos']; l,j,i=src[0]
    if abs(i*G+X0-x)+abs(j*G+Z0-z)>0.01: tracks.append((GNDN,l,x,z,i*G+X0,j*G+Z0))
    if id(t) in ESC: src=src+ESC[id(t)]
    path=search(GNDN,src,[],want_layer=0)
    if path is None: failed.append(('GND via',t['ref'],t['num'])); continue
    commit(GNDN,path); ESC[id(t)]=ESC.get(id(t),[])+path
route_net(GNDN)
print('FAILED',failed)
# ---- prune dead-end stubs, then merge collinear runs
K=lambda x,z:(round(x*1000),round(z*1000))
anchors=set()
for n in terms:
    for t in terms[n]:
        for l in t['layers']: anchors.add((l,)+K(*t['pos']))
for nm,ra,pa,rb,pb in PRE:
    pass
for fp in board.GetFootprints():
    for p in fp.Pads():
        for l,L in ((0,pcbnew.F_Cu),(1,pcbnew.B_Cu)):
            if p.IsOnLayer(L): anchors.add((l,)+K(TM(p.GetPosition().x)-OX,TM(p.GetPosition().y)-OY))
tracks=list(dict.fromkeys(tracks))
tracks=[t for t in tracks if K(t[2],t[3])!=K(t[4],t[5])]
padanch=set(anchors)
while True:
    deg={}
    for n,l,xa,za,xb,zb in tracks:
        for e in ((l,)+K(xa,za),(l,)+K(xb,zb)): deg[e]=deg.get(e,0)+1
    good=[v for v in vias if (deg.get((1,)+K(v[1],v[2]),0)>0 or (1,)+K(v[1],v[2]) in padanch) and (v[0]==GNDN or deg.get((0,)+K(v[1],v[2]),0)>0 or (0,)+K(v[1],v[2]) in padanch)]
    anchors=set(padanch)
    for n,x,z in good: anchors.add((0,)+K(x,z)); anchors.add((1,)+K(x,z))
    keep=[t for t in tracks if all(deg[e]>1 or e in anchors for e in ((t[1],)+K(t[2],t[3]),(t[1],)+K(t[4],t[5])))]
    if len(keep)==len(tracks) and len(good)==len(vias): break
    tracks=keep; vias=good
def merge(tracks):
    changed=True
    while changed:
        changed=False
        deg={}; at={}
        for idx,(n,l,xa,za,xb,zb) in enumerate(tracks):
            for e in ((l,)+K(xa,za),(l,)+K(xb,zb)): deg[e]=deg.get(e,0)+1; at.setdefault(e,[]).append(idx)
        dead=set(); out=[]
        for e,ids in at.items():
            if len(ids)!=2 or e in anchors or ids[0] in dead or ids[1] in dead: continue
            a,b=tracks[ids[0]],tracks[ids[1]]
            pa=[(a[2],a[3]),(a[4],a[5])]; pb=[(b[2],b[3]),(b[4],b[5])]
            oa=[p for p in pa if K(*p)!=e[1:]]; ob=[p for p in pb if K(*p)!=e[1:]]
            if len(oa)!=1 or len(ob)!=1: continue
            ex,ez=e[1]/1000,e[2]/1000
            cr=(oa[0][0]-ex)*(ob[0][1]-ez)-(oa[0][1]-ez)*(ob[0][0]-ex); dt=(oa[0][0]-ex)*(ob[0][0]-ex)+(oa[0][1]-ez)*(ob[0][1]-ez)
            if abs(cr)<1e-6 and dt<0:
                dead.update(ids); out.append((a[0],a[1],oa[0][0],oa[0][1],ob[0][0],ob[0][1])); changed=True
        tracks=[t for k,t in enumerate(tracks) if k not in dead]+out
    return tracks
tracks=merge(tracks)
# ---- write
for n,l,xa,za,xb,zb in tracks:
    t=pcbnew.PCB_TRACK(board); t.SetStart(pcbnew.VECTOR2I(MM(OX+xa),MM(OY+za))); t.SetEnd(pcbnew.VECTOR2I(MM(OX+xb),MM(OY+zb)))
    t.SetWidth(MM(TW)); t.SetLayer(pcbnew.B_Cu if l else pcbnew.F_Cu); t.SetNet(board.FindNet(netname[n])); board.Add(t)
for n,x,z in vias:
    v=pcbnew.PCB_VIA(board); v.SetPosition(pcbnew.VECTOR2I(MM(OX+x),MM(OY+z))); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DR)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(board.FindNet(netname[n])); board.Add(v)
gnd=board.FindNet('/GND') or board.FindNet('GND'); assert gnd
for L in (pcbnew.F_Cu,pcbnew.B_Cu):
    z=pcbnew.ZONE(board); z.SetLayer(L); z.SetNet(gnd); z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o=z.Outline(); o.NewOutline()
    for x,zz_ in ((X0,Z0),(X1,Z0),(X1,Z1),(X0,Z1)): o.Append(MM(OX+x),MM(OY+zz_))
    board.Add(z)
pcbnew.SaveBoard('nz.kicad_pcb',board)
board.GetDesignSettings().m_MinResolvedSpokes=1
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(DST,board)
print('tracks',len(tracks),'vias',len(vias))
