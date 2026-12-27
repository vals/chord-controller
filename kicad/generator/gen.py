import uuid, json, sys
from sx import parse, dump, getsym, pins
U=lambda: str(uuid.uuid4())
ROOT=U(); PROJ='chord-controller'
out=[]; libsyms={}; expected={}; nc_expected=set()
FONT='(effects (font (size 1.27 1.27)))'
def q(s): return '"'+s.replace('"','\\"')+'"'
def f(v): return ('%.4f'%v).rstrip('0').rstrip('.')
# ---- custom XIAO symbol
def xiao_symbol():
    L=[('D0','1'),('D1','2'),('D2','3'),('D3','4'),('D4','5'),('D5','6'),('D6','7'),None,('D11','15'),('D12','16'),('D13','17'),('D14','18'),('D15','19'),('SWDIO','24'),('SWDCLK','25'),('EN','26')]
    R=[('5V','14'),('GND','13'),('3V3','12'),('D10','11'),('D9','10'),('D8','9'),('D7','8'),None,('D16','20'),('D17','21'),('D18','22'),('D19','23'),('BAT+','28'),('BAT-','29'),('GND_TP','27')]
    ps=[]
    for side,lst,x,ang in (('l',L,-15.24,0),('r',R,15.24,180)):
        for i,p in enumerate(lst):
            if not p: continue
            y=17.78-i*2.54
            typ='power_in' if p[0] in('GND','BAT+','BAT-','GND_TP') else 'power_out' if p[0]=='3V3' else 'passive' if p[0]=='5V' else 'bidirectional'
            ps.append(f'(pin {typ} line (at {f(x)} {f(y)} {ang}) (length 2.54) (name {q(p[0])} {FONT}) (number {q(p[1])} {FONT}))')
    return f'''(symbol "XIAO_nRF52840_Plus" (in_bom yes) (on_board yes)
  (property "Reference" "U" (at -12.7 21.59 0) (effects (font (size 1.27 1.27)) (justify left)))
  (property "Value" "XIAO_nRF52840_Plus" (at -12.7 -24.13 0) (effects (font (size 1.27 1.27)) (justify left)))
  (property "Footprint" "chord:XIAO-nRF52840-Plus-SMD" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (property "Datasheet" "https://wiki.seeedstudio.com/XIAO_BLE/" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (symbol "XIAO_nRF52840_Plus_0_1"
    (rectangle (start -12.7 20.32) (end 12.7 -22.86) (stroke (width 0.254) (type default)) (fill (type background)))
    (polyline (pts (xy -12.7 -1.27) (xy 12.7 -1.27)) (stroke (width 0) (type dash)) (fill (type none)))
  )
  (symbol "XIAO_nRF52840_Plus_1_1"
    {chr(10).join(ps)}
  )
)'''
XS=xiao_symbol()
def jack_symbol():
    s=getsym('Connector_Audio','AudioJack4'); s[1]='"PJ-320A"'
    ren={'"T"':'"2"','"R1"':'"3"','"R2"':'"4"','"S"':'"1"'}
    def walk(n):
        for c in n:
            if isinstance(c,list):
                if c[0]=='symbol' and c[1].startswith('"AudioJack4_'): c[1]=c[1].replace('AudioJack4_','PJ-320A_')
                if c[0]=='pin':
                    nu=[k for k in c if isinstance(k,list) and k[0]=='number'][0]; nu[1]=ren[nu[1]]
                else: walk(c)
    walk(s); return dump(s)
JS=jack_symbol()
open('chord.kicad_sym','w').write('(kicad_symbol_lib (version 20220914) (generator chord_gen)\n'+XS+'\n'+JS+'\n)\n')
xs=parse(XS); xpins=pins(xs)
def lib(libname,name):
    key=f'{libname}:{name}'
    if key not in libsyms:
        if libname=='chord': s=parse(XS if name.startswith('XIAO') else JS)
        else: s=getsym(libname,name)
        p=pins(s); s[1]=q(key); libsyms[key]=(s,p)
    return libsyms[key]
def wire(x1,y1,x2,y2): out.append(f'(wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid {U()}))')
def label(net,x,y,ang):
    j={0:'left bottom',180:'right bottom',90:'left bottom',270:'right bottom'}[ang]
    out.append(f'(label {q(net)} (at {f(x)} {f(y)} {ang}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid {U()}))')
def text(s,x,y,size=1.5,bold=False):
    out.append(f'(text {q(s)} (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" bold" if bold else ""}) (justify left bottom)) (uuid {U()}))')
def place(libname,name,ref,value,x,y,nets,fp='',refat=(0,-5.08),valat=(0,5.08),stub=2.54,note=None):
    s,p=lib(libname,name)
    props=[f'(property "Reference" {q(ref)} (at {f(x+refat[0])} {f(y+refat[1])} 0) {FONT})',
           f'(property "Value" {q(value)} (at {f(x+valat[0])} {f(y+valat[1])} 0) {FONT})',
           f'(property "Footprint" {q(fp)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))',
           f'(property "Datasheet" "~" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))']
    if note: props.append(f'(property "Note" {q(note)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))')
    pinl=''.join(f'(pin {q(n)} (uuid {U()})) ' for n in p)
    out.append(f'(symbol (lib_id {q(libname+":"+name)}) (at {f(x)} {f(y)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n  '+'\n  '.join(props)+f'\n  {pinl}\n  (instances (project {q(PROJ)} (path "/{ROOT}" (reference {q(ref)}) (unit 1)))))')
    byname={v[0]:k for k,v in p.items()}
    for key,net in nets.items():
        num=key if key in p else byname[key]
        nm,px,py,ang=p[num]; ax,ay=x+px,y-py
        if net is None:
            out.append(f'(no_connect (at {f(ax)} {f(ay)}) (uuid {U()}))'); nc_expected.add((ref,num)); continue
        if net=='':   # pin touches another pin directly; nothing to draw
            continue
        dx,dy,la={0:(-1,0,180),180:(1,0,0),90:(0,1,270),270:(0,-1,90)}[ang]
        ex,ey=ax+dx*stub,ay+dy*stub
        wire(ax,ay,ex,ey); label(net,ex,ey,la)
        expected.setdefault(net,set()).add((ref,num))
    missing=set(p)-{(k if k in p else byname[k]) for k in nets}
    assert not missing,(ref,missing)
def join(net,*refpins): expected.setdefault(net,set()).update(refpins)

R_FP='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'; D_FP='Diode_SMD:D_SOD-123'
# ---- U1
place('chord','XIAO_nRF52840_Plus','U1','XIAO nRF52840 Plus',63.5,78.74,
 {'D0':'EXP_INT','D1':'KEY_PLAY','D2':'ENC_SW','D3':None,'D4':'SDA','D5':'SCL','D6':'MIDI_TX','D7':'MIDI_RX','D8':'ENC_A','D9':'ENC_B','D10':'BEAT_LED',
  '3V3':'+3V3','GND':'GND','5V':None,'D11':None,'D12':None,'D13':None,'D14':None,'D15':None,'D16':None,'D17':None,'D18':None,'D19':None,'BAT+':'VBAT_SW','BAT-':'GND','SWDIO':None,'SWDCLK':None,'EN':None,'GND_TP':'GND'},
 'chord:XIAO-nRF52840-Plus-SMD',refat=(0,-24.13),valat=(0,26.67),note='Pad positions and numbers follow the Seeed OPL_Kicad_Library footprint XIAO-nRF52840-Plus-SMD.')
text('Pins 1-14: castellated edge. Pins 15-27 (below the dashed line): underside pads, not used.',33.02,110.49,1.2)
text('Only BAT+ / BAT- of the underside pads are used (plated holes, solder from above).',33.02,113.03,1.2)
# ---- expander
KEYS=[('I','GPA6'),('ii','GPA5'),('iii','GPA4'),('IV','GPA3'),('V','GPA2'),('vi','GPA1'),('vii','GPA0'),
      ('Oct-','GPB0'),('Oct+','GPB1'),('7','GPB2'),('sus','GPB3'),('add9','GPB4'),('flip','GPB5'),('Rec','GPB6'),('Play',None)]
KN=lambda nm:'KEY_'+{'Oct-':'OCT_DN','Oct+':'OCT_UP','7':'SEV'}.get(nm,nm).upper()
un={'SCK':'SCL','SDA':'SDA','A0':'GND','A1':'GND','A2':'GND','~{RESET}':'+3V3','INTA':'EXP_INT','INTB':None,'VDD':'+3V3','VSS':'GND','11':None,'14':None,'GPA7':None,'GPB7':None}
for nm,pin in KEYS:
    if pin: un[pin]=KN(nm)
place('Interface_Expansion','MCP23017_SO','U3','MCP23017-E/SO',132.08,78.74,un,'Package_SO:SOIC-28W_7.5x17.9mm_P1.27mm',refat=(-8.89,-31.75),valat=(8.89,31.75),note='I2C address 0x20 (A0-A2 to GND). GPA7 and GPB7 are left unused: the current datasheet makes them output-only.')
place('Device','R','R6','4k7',104.14,35.56,{'1':'+3V3','2':'SDA'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
place('Device','R','R7','4k7',119.38,35.56,{'1':'+3V3','2':'SCL'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
place('Device','C','C2','100n',134.62,35.56,{'1':'+3V3','2':'GND'},'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder',refat=(3.81,-1.27),valat=(3.81,1.27))
# ---- keys
for n,(nm,pin) in enumerate(KEYS):
    i,j=divmod(n,4); cx=187.96+j*40.64; cy=45.72+i*17.78
    place('Switch','SW_Push',f'SW{n+1}',nm,cx,cy,{'1':KN(nm),'2':'GND'},'chord:Kailh_socket_PG1350',refat=(0,-6.35),valat=(0,3.81),note='Kailh Choc v1 hot-swap socket (PG1350). Footprint from daprice/keyswitches.pretty, CC BY-SA 4.0.')
text('KEYS  (each key shorts its input to GND; inputs use internal pull-ups; no diodes needed)',170.18,30.48,1.8,True)
text('14 keys on the MCP23017 expander (I2C 0x20), Play directly on XIAO D1, encoder push on D2.',170.18,34.29,1.3)
# ---- MIDI OUT
text('MIDI OUT  (TRS Type A, 3.3 V drive per MIDI CA-033)',25.4,140.97,1.8,True)
place('Connector_Audio','AudioJack3','J1','MIDI_OUT SJ1-3523N',40.64,160.02,{'T':'MIDI_OUT_TIP','R':'MIDI_OUT_RING','S':'GND'},'chord:Jack_3.5mm_CUI_SJ1-3523N_RoundHoles',refat=(-2.54,-8.89),valat=(-2.54,10.16),note='Same Sky (CUI) SJ1-3523N TRS jack. Pads are named T, R, S in the KiCad library footprint.')
place('Device','R','R2','10R',91.44,160.02,{'1':'MIDI_TX','2':'MIDI_OUT_TIP'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
place('Device','R','R1','33R',111.76,160.02,{'1':'+3V3','2':'MIDI_OUT_RING'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
# ---- MIDI IN
text('MIDI IN  (TRS Type A, opto-isolated; jack sleeve left unconnected)',25.4,203.2,1.8,True)
place('Connector_Audio','AudioJack3','J2','MIDI_IN SJ1-3523N',40.64,231.14,{'T':'MIDI_IN_K','R':'MIDI_IN_RING','S':None},'chord:Jack_3.5mm_CUI_SJ1-3523N_RoundHoles',refat=(-2.54,-8.89),valat=(-2.54,10.16),note='Tip = DIN 5, ring = DIN 4. Sleeve not connected.')
place('Device','R','R3','220R',91.44,231.14,{'1':'MIDI_IN_RING','2':'MIDI_IN_A'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
place('Device','D','D1','1N4148W',114.3,231.14,{'K':'MIDI_IN_A','A':'MIDI_IN_K'},D_FP,refat=(0,-3.81),valat=(0,3.81))
place('Isolator','H11L1','U2','H11L1M',154.94,231.14,{'1':'MIDI_IN_A','2':'MIDI_IN_K','3':None,'4':'MIDI_RX','5':'GND','6':'+3V3'},'Package_DIP:DIP-6_W7.62mm',refat=(5.08,-6.35),valat=(6.35,6.35))
place('Device','R','R4','1k',185.42,231.14,{'1':'+3V3','2':'MIDI_RX'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
place('Device','C','C1','100n',203.2,231.14,{'1':'+3V3','2':'GND'},'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder',refat=(3.81,-1.27),valat=(3.81,1.27))
# ---- power
text('POWER  (battery + through the slide switch to XIAO BAT+; switch must be on to charge)',228.6,140.97,1.8,True)
place('Connector_Generic','Conn_01x02','J3','BATT JST-PH',246.38,157.48,{'1':'VBAT','2':'GND'},'Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal',refat=(1.27,-5.08),valat=(1.27,6.35),note='Check battery lead polarity before plugging in: pin 1 must be +.')
place('Switch','SW_SPDT','SW16','POWER',284.48,157.48,{'B':'VBAT','A':'VBAT_SW','C':None},'Button_Switch_THT:SW_Slide_SPDT_Angled_CK_OS102011MA1Q',refat=(0,-7.62),valat=(0,7.62),note='C&K OS102011MA1QN1, right angle, 4 mm lever. Rated 100 mA.')
# ---- encoder
text('ENCODER  (A/B use internal pull-ups; push switch to XIAO D2)',228.6,180.34,1.8,True)
place('Device','RotaryEncoder_Switch','ENC1','EC11 / PEC11',248.92,195.58,{'A':'ENC_A','B':'ENC_B','C':'GND','S1':'ENC_SW','S2':'GND'},'Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm',refat=(0,-8.89),valat=(0,8.89))
# ---- OLED + LED
text('OLED 0.91in I2C  and  BEAT LED',228.6,215.9,1.8,True)
place('Connector_Generic','Conn_01x04','J4','OLED GND-VCC-SCL-SDA',248.92,228.6,{'1':'GND','2':'+3V3','3':'SCL','4':'SDA'},'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',refat=(1.27,-6.35),valat=(3.81,8.89),note='Use J4 or J5, whichever matches the labels printed on the display module.')
place('Connector_Generic','Conn_01x04','J5','OLED SDA-SCL-VCC-GND',248.92,251.46,{'1':'SDA','2':'SCL','3':'+3V3','4':'GND'},'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',refat=(1.27,-6.35),valat=(3.81,8.89),note='Same signals as J4 in the opposite order.')
place('Device','R','R5','1k',294.64,231.14,{'1':'BEAT_LED','2':'LED_A'},R_FP,refat=(3.81,-1.27),valat=(3.81,1.27))
place('Device','LED','LED1','BEAT',320.04,231.14,{'K':'GND','A':'LED_A'},'LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder',refat=(0,-3.81),valat=(0,3.81))
# ---- notes
text('Chord controller  -  schematic v0.3',25.4,20.32,3,True)
text('All connections are made by net labels: labels with the same name are one net. GND and +3V3 are ordinary labels here, not power symbols.',25.4,25.4,1.3)
for i in range(5): place('Mechanical','MountingHole',f'H{i+1}','M2',330.2+i*12.7,256.54,{},'MountingHole:MountingHole_2.2mm_M2',refat=(0,-5.08),valat=(0,5.08))
for i,s in enumerate(['NOTES','1. Custom footprints are in chord.pretty: U1 (from Seeed pad data), SW1-SW15 (Kailh Choc hot-swap), See the Note field on each part.',
 '2. J4 and J5 carry the same four display signals in opposite orders; fit the display on the one whose labels match the module.',
 '3. D3 is spare. XIAO underside signal pads are unused, so the module solders by its edge pins only. D16 (internal) is battery sense.','5. MCP23017 INTA (set to mirror both ports) goes to D0 so the firmware can sleep until a key changes. R6/R7 can be left off if the OLED module has its own pull-ups.',
 '4. UART: D6 = TX, D7 = RX at 31250 baud. I2C: D4 = SDA, D5 = SCL.']):
    text(s,25.4,262.89+i*3.81,1.3,i==0)
libtxt='\n'.join(dump(s) for s,_ in libsyms.values())
sch=f'''(kicad_sch (version 20230121) (generator eeschema)
(uuid {ROOT})
(paper "A3")
(title_block (title "Chord controller") (date "2026-12-05") (rev "0.3") (comment 1 "XIAO nRF52840 Plus, 15 keys + encoder, MCP23017 expander, MIDI out/in on TRS Type A"))
(lib_symbols
{libtxt}
)
'''+'\n'.join(out)+'\n(sheet_instances (path "/" (page "1")))\n)\n'
open(f'{PROJ}.kicad_sch','w').write(sch)
open(f'{PROJ}.kicad_pro','w').write(json.dumps({"meta":{"filename":f"{PROJ}.kicad_pro","version":1}},indent=2))
open('fp-lib-table','w').write('(fp_lib_table\n  (lib (name "chord")(type "KiCad")(uri "${KIPRJMOD}/chord.pretty")(options "")(descr "Chord controller footprints"))\n)\n')
open('sym-lib-table','w').write('(sym_lib_table\n  (lib (name "chord")(type "KiCad")(uri "${KIPRJMOD}/chord.kicad_sym")(options "")(descr "Chord controller custom symbols"))\n)\n')
json.dump({'nets':{k:sorted(map(list,v)) for k,v in expected.items()},'nc':sorted(map(list,nc_expected))},open('expected.json','w'),indent=1)
print(len(out),'items;',len(expected),'nets')
