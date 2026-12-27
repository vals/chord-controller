o=[]
def L(x1,y1,x2,y2,w=2,c='#1f2a37'): o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
def P(pts): 
    for a,b in zip(pts,pts[1:]): L(*a,*b)
def T(x,y,s,size=17,anchor='start',w=400,c='#1f2a37',fam='Helvetica,Arial,sans-serif'): o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{w}" fill="{c}" font-family="{fam}">{s}</text>')
def R(x,y,w,h,fill='none',st='#1f2a37',sw=2,rx=4): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{st}" stroke-width="{sw}" rx="{rx}"/>')
def dot(x,y): o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#1f2a37"/>')
def net(x,y,name,side='r',c='#0b63b6'):
    # net label flag; side = direction the flag points away from the wire end
    w=len(name)*9.6+18
    if side=='r': o.append(f'<path d="M{x} {y} l10 -12 h{w} v24 h-{w} z" fill="#e8f1fb" stroke="{c}" stroke-width="1.5"/>'); T(x+14,y+5.5,name,15,'start',600,c,'Menlo,monospace')
    else: o.append(f'<path d="M{x} {y} l-10 -12 h-{w} v24 h{w} z" fill="#e8f1fb" stroke="{c}" stroke-width="1.5"/>'); T(x-14,y+5.5,name,15,'end',600,c,'Menlo,monospace')
def pwr(x,y,name): net(x,y,name,'r','#b3261e') if False else None
def res(x,y,ref,val,l=60):  # horizontal resistor starting at x,y ; returns end x
    R(x,y-9,l,18,'#fff'); T(x+l/2,y-15,f'{ref} {val}',14,'middle'); return x+l
def diode(x,y,ref=None,l=26): # pointing right (anode left)
    o.append(f'<path d="M{x} {y-9} L{x+l-8} {y} L{x} {y+9} Z" fill="#1f2a37"/>'); L(x+l-8,y-10,x+l-8,y+10,2.5)
    if ref: T(x+l/2-4,y+25,ref,12,'middle',400,'#5b6673')
    return x+l-8
def sw(x,y,l=40): # open switch
    o.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#fff" stroke="#1f2a37" stroke-width="2"/><circle cx="{x+l}" cy="{y}" r="3.5" fill="#fff" stroke="#1f2a37" stroke-width="2"/>'); L(x+3,y-2,x+l-4,y-15)
    return x+l
def block(x,y,w,h,title): R(x,y,w,h,'#fbfaf7','#c9c4ba',1.5,10); T(x+16,y+28,title,19,'start',700)
def gnd(x,y): L(x,y,x,y+12); L(x-12,y+12,x+12,y+12); L(x-7,y+17,x+7,y+17); L(x-3,y+22,x+3,y+22)
def v33(x,y): L(x,y,x,y-12); L(x-10,y-12,x+10,y-12); T(x,y-18,'3V3',13,'middle',700,'#b3261e')

W,H=2240,1500
T(40,50,'Chord controller: schematic v0.1',30,'start',700); T(40,78,'Net labels with the same name are connected. Block-level drawing for review; the KiCad schematic will follow this.',17,c='#5b6673')
# ---- XIAO
block(40,100,680,680,'U1  Seeed XIAO nRF52840 Plus')
bx,by,bw,bh=290,170,180,380; R(bx,by,bw,bh,'#fff'); R(bx+60,by-14,60,26,'#d9dde2'); T(bx+90,by+4,'USB-C',12,'middle')
left=[('D0','COL0'),('D1','COL1'),('D2','COL2'),('D3','COL3'),('D4','SDA'),('D5','SCL'),('D6','MIDI_TX')]
right=[('5V',None),('GND','GND'),('3V3','3V3'),('D10','BEAT_LED'),('D9','ENC_B'),('D8','ENC_A'),('D7','MIDI_RX')]
for i,(p,n) in enumerate(left):
    y=by+45+i*48; L(bx-60,y,bx,y); T(bx+10,y+5,p,15,w=600); net(bx-60,y,n,'l')
for i,(p,n) in enumerate(right):
    y=by+45+i*48; L(bx+bw,y,bx+bw+60,y); T(bx+bw-10,y+5,p,15,'end',600)
    if n=='GND': gnd(bx+bw+60,y-0)
    elif n=='3V3': net(bx+bw+60,y,'3V3','r','#b3261e')
    elif n: net(bx+bw+60,y,n,'r')
    else: T(bx+bw+68,y+5,'not connected',13,c='#5b6673')
T(60,590,'Bottom pads (soldered through plated holes in the PCB)',15,w=700)
pads=[('D11','ROW0'),('D12','ROW1'),('D13','ROW2'),('D17','ROW3'),('BAT+','VBAT_SW'),('BAT−','GND')]
for i,(p,n) in enumerate(pads):
    x=70+(i%3)*220; y=625+(i//3)*44; T(x,y+5,p,15,w=600); L(x+48,y,x+70,y); net(x+70,y,n,'r','#b3261e' if n=='VBAT_SW' else '#0b63b6')
T(60,718,'Spare: D18, D19.  Unused: D14, D15 (NFC antenna pins).  D16 is the internal battery-voltage sense.',14,c='#5b6673')
T(60,742,'Edge pins D0 to D10 are castellated; only the four ROW lines and the battery use bottom pads.',14,c='#5b6673')
T(60,766,'Pin names and functions per the Seeed wiki pin map for the Plus.',14,c='#5b6673')
# ---- matrix
block(750,100,800,680,'Key matrix 4 × 4  (15 keys + encoder push)')
keys=[['I','ii','iii','IV'],['V','vi','vii°','Oct −'],['Oct +','7','sus','add9'],['flip','Rec','Play','Enc push']]
cx0,ry0,dx,dy=830,290,170,125
n=1
for j in range(4):
    x=cx0+j*dx; L(x,170,x,ry0+3*dy-62); net(x,170,f'COL{j}','r'); 
for i in range(4):
    y=ry0+i*dy; L(cx0+60,y,cx0+3*dx+140,y); net(cx0+3*dx+140,y,f'ROW{i}','r') if False else None
    T(770,y+5,f'ROW{i}',15,w=600,c='#0b63b6',fam='Menlo,monospace'); L(826,y,cx0+60,y,2,'#1f2a37') if False else None
for i in range(4):
    y=ry0+i*dy
    for j in range(4):
        x=cx0+j*dx; yy=y-62; dot(x,yy); L(x,yy,x+18,yy); e=sw(x+18,yy,38); L(e+3,yy,e+14,yy); d=diode(e+14,yy,f'D{n}'); L(d,yy,d+16,yy); L(d+16,yy,d+16,y); dot(d+16,y)
        T(x+37,yy-24,keys[i][j],15,'middle',700); T(x+37,yy+24,f'SW{n}' if n<16 else 'ENC1',12,'middle',400,'#5b6673'); n+=1
    L(cx0+90,y,cx0+3*dx+120,y); L(cx0+90,y,790,y) if False else None
    # row label at right
    net(cx0+3*dx+120,y,f'ROW{i}','r')
for i in range(4):
    o.pop(o.index(next(s for s in o if f'>ROW{i}</text>' in s and 'x="770"' in s)))
T(770,722,'Columns are inputs with internal pull-ups. Rows are driven low one at a time.',14,c='#5b6673')
T(770,744,'Diodes D1 to D16: 1N4148W, cathode towards the row.',14,c='#5b6673')
T(770,766,'SW1 to SW15 are Kailh Choc hot-swap sockets. The encoder push switch takes the 16th position.',14,c='#5b6673')
# ---- MIDI OUT
block(40,800,680,290,'MIDI OUT  (TRS Type A, 3.3 V drive per CA-033)')
y=880; net(150,y,'MIDI_TX','l'); L(150,y,230,y); e=res(230,y,'R2','10 Ω'); L(e,y,520,y); T(528,y+5,'TIP  (DIN pin 5, sink)',15)
y=940; net(150,y,'3V3','l','#b3261e'); L(150,y,230,y); e=res(230,y,'R1','33 Ω'); L(e,y,520,y); T(528,y+5,'RING  (DIN pin 4, source)',15)
y=1000; L(440,y,520,y); gnd(440,y); T(528,y+5,'SLEEVE  (shield)',15)
R(520,850,180,180,'none','#1f2a37',2); T(610,1052,'J1  3.5 mm TRS jack',14,'middle',600)
# ---- MIDI IN
block(40,1110,1100,360,'MIDI IN  (TRS Type A, opto-isolated)')
R(70,1180,170,170,'none'); T(155,1372,'J2  3.5 mm TRS jack',14,'middle',600)
T(80,1215,'RING  (pin 4)',15); T(80,1275,'TIP  (pin 5)',15); T(80,1335,'SLEEVE: not connected',13,c='#5b6673')
ya,yk=1210,1270
L(240,ya,300,ya); e=res(300,ya,'R3','220 Ω'); L(e,ya,560,ya); L(240,yk,560,yk)
# protection diode between lines (anode on TIP line, cathode on RING line)
dx_=450; dot(dx_,ya); dot(dx_,yk); L(dx_,ya,dx_,ya+16); L(dx_,yk,dx_,yk-16)
o.append(f'<path d="M{dx_-10} {yk-16} L{dx_+10} {yk-16} L{dx_} {ya+18} Z" fill="#1f2a37"/>'); L(dx_-11,ya+16,dx_+11,ya+16,2.5); T(dx_+18,(ya+yk)/2+5,'D17 1N4148',13)
R(560,1180,200,170,'#fff'); T(660,1172,'U2  H11L1',15,'middle',700)
T(570,ya+5,'1 A',14); T(570,yk+5,'2 K',14); T(750,1215,'VCC 6',14,'end'); T(750,1275,'VO 4',14,'end'); T(750,1335,'GND 5',14,'end')
L(760,1210,900,1210); v33(900,1210); dot(840,1210); L(840,1210,840,1222); L(828,1222,852,1222,2.5); L(828,1230,852,1230,2.5); L(840,1230,840,1240); T(858,1232,'C1 100 nF',13); gnd(840,1238)
L(760,1270,1000,1270); net(1000,1270,'MIDI_RX','r'); dot(950,1270); L(950,1270,950,1250); R(941,1195,18,55,'#fff'); L(950,1195,950,1182); v33(950,1182); T(966,1228,'R4 1 kΩ',13)
L(760,1330,800,1330); gnd(800,1330)
T(70,1420,'Opto LED: RING through R3 to anode (pin 1), TIP to cathode (pin 2). D17 protects against a reversed cable.',14,c='#5b6673')
T(70,1444,'The jack sleeve is left open on an input so there is no ground loop between devices.',14,c='#5b6673')
# ---- Power
block(750,800,800,290,'Power')
R(780,870,120,110,'#fff'); T(840,915,'BT1',15,'middle',700); T(840,938,'LiPo 1S',13,'middle'); T(840,958,'JST-PH',13,'middle')
y=895; L(900,y,980,y); T(908,y-8,'+',16,w=700); R(980,y-22,90,104,'#fff'); T(1025,y+28,'J3',14,'middle',700); T(1025,y+48,'JST-PH',13,'middle'); L(1070,y,1130,y); e=sw(1130,y,44); T(1152,y+26,'SW16 slide',13,'middle'); L(e+3,y,1300,y); net(1300,y,'VBAT_SW','r','#b3261e')
y=955; L(900,y,980,y); T(908,y-8,'−',16,w=700); L(1070,y,1130,y); gnd(1130,y)
T(780,1030,'VBAT_SW goes to the XIAO BAT+ pad. The XIAO charges the cell from USB-C and makes the 3V3 rail.',14,c='#5b6673')
T(780,1054,'The switch must be ON for the battery to charge. Battery voltage is read inside the XIAO (P0.31).',14,c='#5b6673')
# ---- Encoder / OLED / LED
block(1170,1110,380,360,'Encoder, OLED, beat LED')
R(1200,1175,110,110,'#fff'); T(1255,1167,'ENC1 EC11',14,'middle',700)
for i,(p,nn) in enumerate([('A','ENC_A'),('B','ENC_B'),('C',None)]):
    y=1195+i*34; T(1300,y+5,p,14,'end'); L(1310,y,1350,y)
    if nn: net(1350,y,nn,'r')
    else: L(1350,y,1380,y); gnd(1380,y)
T(1400,1268,'Push: matrix',13,c='#5b6673'); T(1400,1284,'position 16',13,c='#5b6673')
R(1200,1325,110,130,'#fff'); T(1255,1317,'OLED 0.91"',14,'middle',700)
for i,(p,nn) in enumerate([('VCC','3V3'),('GND',None),('SCL','SCL'),('SDA','SDA')]):
    y=1345+i*30; T(1300,y+5,p,14,'end'); L(1310,y,1350,y)
    if nn: net(1350,y,nn,'r','#b3261e' if nn=='3V3' else '#0b63b6')
    else: L(1350,y,1380,y); gnd(1380,y)
# LED
y=1250; 
# ---- right column: LED + notes
block(1580,100,620,1370,'Beat LED and notes')
y=180; net(1700,y,'BEAT_LED','l'); L(1700,y,1740,y); e=res(1740,y,'R5','1 kΩ'); L(e,y,1840,y); d=diode(1840,y,'LED1'); L(d,y,1900,y); gnd(1900,y)
notes=['<tspan font-weight="700">Pin budget</tspan>','Matrix 8, encoder A/B 2, I2C 2, MIDI TX/RX 2, LED 1 = 15 pins.','The Plus has 17 free GPIO (D0 to D13, D17 to D19) without','touching the NFC pins, so 2 are spare.','',
'<tspan font-weight="700">Why the rows are on bottom pads</tspan>','D11 to D19 exist only as pads under the board. Rows are slow','signals, so they are the safest to put there. Each pad gets a','plated hole in the main PCB so it can be soldered from the','other side with a normal iron.','',
'<tspan font-weight="700">Wake from sleep</tspan>','With all rows held low, any key press pulls a column low.','The nRF52840 can wake from deep sleep on that edge.','',
'<tspan font-weight="700">I2C</tspan>','D4 = SDA and D5 = SCL are the XIAO defaults. Common','0.91" OLED modules carry their own pull-up resistors.','Check the pin order of the module you buy; it varies.','',
'<tspan font-weight="700">UART</tspan>','D6 = TX and D7 = RX are the XIAO defaults (Serial1),','31,250 baud for MIDI.','',
'<tspan font-weight="700">Encoder</tspan>','A and B use internal pull-ups; common pin to ground.','Footprint fits EC11 and Bourns PEC11.','',
'<tspan font-weight="700">To confirm before PCB layout</tspan>','1. Exact positions of the Plus bottom pads and BAT pads','    (from Seeed&#39;s footprint file).','2. That D11 to D13 and D17 work as plain GPIO in the','    Seeed nRF52 Arduino core for the Plus.','3. Jack part number and its tip/ring/sleeve pin mapping.','4. OLED module pin order.']
for i,s in enumerate(notes): T(1605,250+i*27,s,15.5)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#ffffff"/>'+''.join(o)+'</svg>'
open('schematic.svg','w').write(svg)
open('s.html','w').write(f'<html><body style="margin:0">{svg}</body></html>')
