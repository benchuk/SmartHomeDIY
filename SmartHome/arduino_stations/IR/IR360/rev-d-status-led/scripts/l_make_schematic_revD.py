
"""Rev D step C (from Rev B step E): rebuild a clean schematic whose netlist is taken 1:1 from the routed Rev B board.
Every symbol pin gets a net label (or a no-connect flag); symbols live in a project library (IR360)."""
import sys, uuid, json, re
import sexpr as S
from sexpr import Q
import pcbmodel as P
pcb_path, old_sch, out_sch, out_lib = sys.argv[1:5]
B=P.Board(pcb_path)
padnet={(p['ref'],p['num']):('' if p['net'].startswith('unconnected') else p['net']) for p in B.pads}
pcbt=S.loads(open(pcb_path).read())
fpprops={}
for f in S.kids(pcbt,'footprint'):
    props={p[1]:p[2] for p in S.kids(f,'property')}
    fpprops[props['Reference']]=(f[1],props)
old=S.loads(open(old_sch).read()); ROOT=str(S.kid(old,'uuid')[1])
olduuid={}
for s in S.kids(old,'symbol'):
    ref=[p[2] for p in S.kids(s,'property') if p[1]=='Reference'][0]; olduuid[ref]=str(S.kid(s,'uuid')[1])
U=lambda: str(uuid.uuid4())
FONT=['effects',['font',['size','1.27','1.27']]]
def eff(hide=False,justify=None):
    e=['effects',['font',['size','1.27','1.27']]]
    if justify: e.append(['justify']+justify)
    if hide: e.append(['hide','yes'])
    return e
def f(x): return f"{x:.4f}".rstrip('0').rstrip('.')
# ---------- symbol library (lib coords: y up) ----------
def rect(x0,y0,x1,y1): return ['rectangle',['start',f(x0),f(y0)],['end',f(x1),f(y1)],['stroke',['width','0.254'],['type','default']],['fill',['type','background']]]
def poly(pts,fill='none',w='0.254'): return ['polyline',['pts']+[['xy',f(x),f(y)] for x,y in pts],['stroke',['width',w],['type','default']],['fill',['type',fill]]]
def pin(num,name,x,y,ang,length=2.54,etype='passive'):
    return ['pin',etype,'line',['at',f(x),f(y),str(ang)],['length',f(length)],['name',Q(name),eff()],['number',Q(num),eff()]]
LIB={}
def libsym(name,refprefix,graphics,pins,shownames=False,value=''):
    LIB[name]=dict(ref=refprefix,graphics=graphics,pins=pins,shownames=shownames)
# 2-pin vertical parts: pin1 top (0,+5.08), pin2 bottom (0,-5.08)
libsym('R','R',[rect(-1.016,-2.54,1.016,2.54)],[pin('1','1',0,5.08,270),pin('2','2',0,-5.08,90)])
libsym('C','C',[poly([(-2.032,0.762),(2.032,0.762)],w='0.508'),poly([(-2.032,-0.762),(2.032,-0.762)],w='0.508')],[pin('1','1',0,5.08,270,4.318),pin('2','2',0,-5.08,90,4.318)])
libsym('C_Polarized','C',[rect(-2.286,0.508,2.286,1.016),poly([(-2.286,-0.762),(2.286,-0.762)],w='0.508'),poly([(-1.778,2.286),(-0.762,2.286)]),poly([(-1.27,1.778),(-1.27,2.794)])],[pin('1','+',0,5.08,270,4.064),pin('2','-',0,-5.08,90,4.318)])
libsym('LED','D',[poly([(-1.27,1.27),(1.27,1.27),(0,-1.27),(-1.27,1.27)],fill='none'),poly([(-1.27,-1.27),(1.27,-1.27)]),poly([(1.778,0),(3.048,1.27)]),poly([(1.778,-1.016),(3.048,0.254)])],[pin('1','A',0,5.08,270,3.81),pin('2','K',0,-5.08,90,3.81)])
libsym('NMOS','Q',[rect(-2.54,-3.81,2.54,3.81)],[pin('1','G',-7.62,0,0,5.08),pin('3','D',0,7.62,270,3.81),pin('2','S',0,-7.62,90,3.81)],shownames=True)
libsym('TSOP38438','U',[rect(-5.08,-5.08,5.08,5.08)],[pin('1','OUT',-10.16,2.54,0,5.08),pin('2','GND',-10.16,0,0,5.08),pin('3','VS',-10.16,-2.54,0,5.08)],shownames=True)
names_u1={1:'IO21',2:'IO20',3:'IO10',4:'IO9',5:'IO8',6:'IO7',7:'IO6',8:'IO5',9:'IO0',10:'IO1',11:'IO2',12:'IO3/IR_RX',13:'IO4/IR_TX',14:'3V3',15:'GND',16:'5V'}
u1p=[]
for k in range(8):
    u1p.append(pin(str(k+1),names_u1[k+1],-15.24,8.89-k*2.54,0,5.08))
    u1p.append(pin(str(k+9),names_u1[k+9],15.24,8.89-k*2.54,180,5.08))
libsym('WS2812B','D',[rect(-5.08,-5.08,5.08,5.08)],[pin('1','VDD',0,10.16,270,5.08),pin('3','VSS',0,-10.16,90,5.08),pin('4','DIN',-10.16,0,0,5.08),pin('2','DOUT',10.16,0,180,5.08)],shownames=True)
libsym('74AHCT1G125','U',[rect(-5.08,-5.08,5.08,5.08)],[pin('2','A',-10.16,0,0,5.08),pin('1','~{OE}',-10.16,-2.54,0,5.08),pin('4','Y',10.16,0,180,5.08),pin('5','VCC',0,10.16,270,5.08),pin('3','GND',0,-10.16,90,5.08)],shownames=True)
libsym('ESP32-C3-SuperMini','U',[rect(-10.16,-11.43,10.16,11.43)],u1p,shownames=True)
libsym('TestPoint','TP',[['circle',['center','0','0.762'],['radius','0.762'],['stroke',['width','0.254'],['type','default']],['fill',['type','none']]]],[pin('1','1',0,-2.54,90,1.778)])
def libsym_sexpr(name,full):
    L=LIB[name]
    s=['symbol',Q(full),['pin_numbers',['hide','yes' if name in('R','C','C_Polarized','LED','TestPoint') else 'no']],['pin_names',['offset','1.016']]+([] if L['shownames'] else [['hide','yes']]),['exclude_from_sim','no'],['in_bom','yes'],['on_board','yes']]
    s.append(['property',Q('Reference'),Q(L['ref']),['at','2.54','2.54','0'],eff(justify=['left'])])
    s.append(['property',Q('Value'),Q(name),['at','2.54','0','0'],eff(justify=['left'])])
    s.append(['property',Q('Footprint'),Q(''),['at','0','0','0'],eff(hide=True)])
    s.append(['property',Q('Datasheet'),Q(''),['at','0','0','0'],eff(hide=True)])
    s.append(['property',Q('Description'),Q(''),['at','0','0','0'],eff(hide=True)])
    s.append(['symbol',Q(name+'_0_1')]+L['graphics'])
    s.append(['symbol',Q(name+'_1_1')]+L['pins'])
    return s
# ---------- placement (schematic coords, mm, y down; all on 1.27 grid) ----------
G=1.27
def g(v): return round(v/G)*G
place={}  # ref -> (libname, x, y)
place['U1']=('ESP32-C3-SuperMini',g(76.2),g(101.6))
place['U2']=('TSOP38438',g(190.5),g(76.2)); place['R13']=('R',g(152.4),g(63.5)); place['C4']=('C',g(165.1),g(88.9)); place['C5']=('C',g(177.8),g(88.9))
for i in range(8):
    x=g(228.6+i*20.32); place[f'R{i+1}']=('R',x,g(60.96)); place[f'D{i+1}']=('LED',x,g(86.36))
for i,(q,rg,rpd) in enumerate([('Q1','R9','R11'),('Q2','R10','R12')]):
    x0=g(254+i*76.2); place[q]=('NMOS',x0,g(139.7)); place[rg]=('R',x0-g(25.4),g(127)); place[rpd]=('R',x0-g(12.7),g(152.4))
for i,c in enumerate(['C1','C2','C3']): place[c]=('C_Polarized' if c=='C1' else 'C',g(38.1+i*15.24),g(165.1))
for i in range(4): place[f'TP{i+1}']=('TestPoint',g(101.6+i*15.24),g(165.1))
# Rev D status LED group
place['U3']=('74AHCT1G125',g(114.3),g(215.9)); place['R14']=('R',g(139.7),g(215.9)); place['D9']=('WS2812B',g(165.1),g(215.9))
place['C6']=('C',g(190.5),g(215.9)); place['C7']=('C',g(101.6),g(203.2))
# rotate 2-pin parts? keep upright.
items=[]; labels=[]; ncs=[]
def pin_points(libname):
    out=[]
    for p in LIB[libname]['pins']:
        at=S.kid(p,'at'); num=S.kid(p,'number')[1]
        out.append((str(num),float(at[1]),float(at[2]),int(at[3])))
    return out
netcount={}
for ref,(ln,x,y) in place.items():
    for num,px,py,ang in pin_points(ln):
        n=padnet.get((ref,num),None)
        if n is None: raise SystemExit(f'no pad {ref}.{num}')
        if n: netcount[n]=netcount.get(n,0)+1
for ref,(ln,x,y) in place.items():
    fpname,props=fpprops[ref]
    sym=['symbol',['lib_id',Q('IR360:'+ln)],['at',f(x),f(y),'0'],['unit','1'],['exclude_from_sim','no'],['in_bom','yes' if not ref.startswith('TP') else 'no'],['on_board','yes'],['dnp','no'],['uuid',olduuid.get(ref,U())]]
    sym.append(['property',Q('Reference'),Q(ref),['at',f(x+3.81),f(y-1.27),'0'],eff(justify=['left'])])
    sym.append(['property',Q('Value'),Q(props.get('Value','')),['at',f(x+3.81),f(y+1.27),'0'],eff(justify=['left'])])
    sym.append(['property',Q('Footprint'),Q(fpname),['at',f(x),f(y),'0'],eff(hide=True)])
    sym.append(['property',Q('Datasheet'),Q(props.get('Datasheet','')),['at',f(x),f(y),'0'],eff(hide=True)])
    sym.append(['property',Q('Description'),Q(props.get('Description','')),['at',f(x),f(y),'0'],eff(hide=True)])
    for k,v in props.items():
        if k in('Reference','Value','Datasheet','Description'): continue
        sym.append(['property',Q(k),Q(v),['at',f(x),f(y),'0'],eff(hide=True)])
    for num,px,py,ang in pin_points(ln):
        sym.append(['pin',Q(num),['uuid',U()]])
        X,Y=x+px,y-py
        n=padnet[(ref,num)]
        if not n: ncs.append(['no_connect',['at',f(X),f(Y)],['uuid',U()]]); continue
        la={0:180,180:0,270:90,90:270}[ang]
        just={0:['left','bottom'],180:['right','bottom'],90:['left','bottom'],270:['right','bottom']}[la]
        labels.append(['global_label',Q(n),['shape','passive'],['at',f(X),f(Y),str(la)],['fields_autoplaced','yes'],eff(justify=[just[0]]),['uuid',U()],['property',Q('Intersheetrefs'),Q('$'+'{INTERSHEET_REFS}'),['at',f(X),f(Y),'0'],eff(hide=True)]])
    sym.append(['instances',['project',Q('ir360'),['path',Q('/'+ROOT),['reference',Q(ref)],['unit','1']]]])
    items.append(sym)
single=[n for n,c in netcount.items() if c<2]
if single: raise SystemExit(f'nets with a single pin: {single}')
notes=[['text',Q(t),['exclude_from_sim','no'],['at',f(x),f(y),'0'],['effects',['font',['size',s,s]],['justify','left','bottom']],['uuid',U()]] for t,x,y,s in [
    ('IR360 Rev D - schematic rebuilt from the routed board netlist (net labels at every pin).',25.4,25.4,'2.54'),
    ('Receiver: TSOP38438 U2 + 100R/4.7uF/100nF supply filter (R13, C4, C5). Rev B: U2 group moved to the right board edge, faces +x.',25.4,31.75,'1.778'),
    ('ESP32-C3 SuperMini on 2x 1x8 sockets. GPIO3 = IR_RX, GPIO4 = IR_TX (unchanged).',25.4,36.83,'1.778'),
    ('Rev D status LED: WS2812B-5050 (D9) on 5 V, data from GPIO10 through SN74AHCT1G125 (U3, 3.3 V -> 5 V) and 330R (R14). C6/C7 100nF local decoupling.',88.9,190.5,'1.778'),
    ('IR transmit: 2 banks (DRAIN_A: D1-D4, DRAIN_B: D5-D8), each switched by an AO3400A.',228.6,40.64,'1.778')]]
sch=['kicad_sch',['version','20250114'],['generator',Q('ir360_revb_tools')],['generator_version',Q('1.0')],['uuid',ROOT],['paper',Q('A3')],
     ['title_block',['title',Q('IR360 - 360 degree IR blaster')],['date',Q('2026-12-16')],['rev',Q('D')],['comment','1',Q('Rev D: RGB status LED (WS2812B) under a lid light pipe; Rev C: module at the -Y edge')]],
     ['lib_symbols']+[libsym_sexpr(n,'IR360:'+n) for n in LIB]]+items+labels+ncs+notes+[['sheet_instances',['path',Q('/'),['page',Q('1')]]],['embedded_fonts','no']]
open(out_sch,'w').write(S.dumps(sch)+'\n')
lib=['kicad_symbol_lib',['version','20241209'],['generator',Q('ir360_revb_tools')],['generator_version',Q('1.0')]]+[libsym_sexpr(n,n) for n in LIB]
open(out_lib,'w').write(S.dumps(lib)+'\n')
print('symbols',len(items),'labels',len(labels),'no-connects',len(ncs),'nets',len(netcount))
