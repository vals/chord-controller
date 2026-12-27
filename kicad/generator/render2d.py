import subprocess,cairosvg,io,sys,pcbnew
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
PCB=sys.argv[1]; S=24  # px per mm
X0,X1,Y0,Y1=82-3,218+3,63-4,133+3
def layer(name):
    subprocess.run(['kicad-cli','pcb','export','svg','--page-size-mode','0','--exclude-drawing-sheet','--black-and-white','-l',name,'-o','_l.svg',PCB],capture_output=True)
    png=cairosvg.svg2png(url='_l.svg',scale=S*25.4/96 if False else None,output_width=int(297*S),background_color='white')
    im=Image.open(io.BytesIO(png)).convert('L').crop((X0*S,Y0*S,X1*S,Y1*S))
    return np.array(im)<128
b=pcbnew.LoadBoard(PCB)
def side(cu,mask,silk,flip,out):
    Cu,Mk,Sk=layer(cu),layer(mask),layer(silk)
    H,W=Cu.shape
    shape=Image.new('L',(W,H),0); d=ImageDraw.Draw(shape)
    d.rounded_rectangle(((82-X0)*S,(63-Y0)*S,(218-X0)*S,(133-Y0)*S),radius=3*S,fill=255)
    board=np.array(shape)>0
    img=np.zeros((H,W,3),np.uint8); img[:]=(244,244,240)
    img[board]=(22,78,52)
    img[board&Cu]=(30,104,68)
    img[board&Mk]=(150,125,80)
    img[board&Mk&Cu]=(218,180,70)
    img[board&Sk&~Mk]=(240,240,235)
    im=Image.fromarray(img); d=ImageDraw.Draw(im)
    def hole(x,y,rx,ry):
        d.ellipse(((x-X0-rx)*S,(y-Y0-ry)*S,(x-X0+rx)*S,(y-Y0+ry)*S),fill=(244,244,240) if rx>0.6 else (40,34,24))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            ds=p.GetDrillSize()
            if ds.x>0:
                w,h=pcbnew.ToMM(ds.x)/2,pcbnew.ToMM(ds.y)/2
                if round(p.GetOrientationDegrees())%180==90: w,h=h,w
                hole(pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y),w,h)
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA': hole(pcbnew.ToMM(t.GetPosition().x),pcbnew.ToMM(t.GetPosition().y),0.15,0.15)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((W//2,H//2),Image.LANCZOS); im.save(out); print(out,im.size)
side('F.Cu','F.Mask','F.SilkS',False,'board-front.png')
side('B.Cu','B.Mask','B.SilkS',True,'board-back.png')
