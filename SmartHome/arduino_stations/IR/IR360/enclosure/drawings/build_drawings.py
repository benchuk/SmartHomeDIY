"""A3 manufacturing drawings from read-only FreeCAD hidden-line projections.
Units: mm. These are proposed finished-part requirements for a prototype.
"""
from pathlib import Path
import json,math,hashlib,csv,shutil
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT.parent/'parameters.json').read_text())
PCB=json.loads((ROOT.parent/'pcb-input.json').read_text())
G=json.loads((ROOT/'evidence/cad-geometry.json').read_text())
for name in ['Base','Lid']:
 assert G[name]['valid'] and G[name]['solids']==1
assert G['cad_sha256']==hashlib.sha256((ROOT.parent/'IR360-Enclosure.FCStd').read_bytes()).hexdigest()
fontdir=Path('/System/Library/Fonts/Supplemental')
pdfmetrics.registerFont(TTFont('Arial',str(fontdir/'Arial.ttf')))
pdfmetrics.registerFont(TTFont('Arial-Bold',str(fontdir/'Arial Bold.ttf')))
PDF=ROOT/'IR360-Mechanical-Manufacturing-RevA.pdf'
c=canvas.Canvas(str(PDF),pagesize=(420*mm,297*mm),pageCompression=1)
c.setTitle('IR360 - Mechanical manufacturing drawings - Rev A prototype')
c.setAuthor('IR360 project')
BLUE=(.12,.22,.30); GRAY=(.42,.46,.49)
def text(x,y,s,size=3,bold=False,color=BLUE,align='left'):
 c.setFillColorRGB(*color);c.setFont('Arial-Bold' if bold else 'Arial',size)
 getattr(c,{'left':'drawString','center':'drawCentredString','right':'drawRightString'}[align])(x,y,str(s))
def line(x1,y1,x2,y2,width=.22,color=BLUE,dash=None):
 c.setStrokeColorRGB(*color);c.setLineWidth(width);c.setDash(dash or [])
 c.line(x1,y1,x2,y2);c.setDash([])
def path(points,width=.22,color=BLUE,dash=None,close=False,fill=False):
 if len(points)<2:return
 c.setStrokeColorRGB(*color);c.setFillColorRGB(.94,.95,.96);c.setLineWidth(width);c.setDash(dash or [])
 p=c.beginPath();p.moveTo(*points[0])
 for xy in points[1:]:p.lineTo(*xy)
 if close:p.close()
 c.drawPath(p,stroke=1,fill=int(fill));c.setDash([])
def circle(x,y,r,width=.2,dash=None):
 c.setStrokeColorRGB(*BLUE);c.setLineWidth(width);c.setDash(dash or []);c.circle(x,y,r,stroke=1,fill=0);c.setDash([])
def arrow(x,y,ux,uy):
 l=2;w=.65
 path([(x+l*ux-w*uy,y+l*uy+w*ux),(x,y),(x+l*ux+w*uy,y+l*uy-w*ux)],.2)
def dimh(x1,x2,featurey,y,label):
 for x in [x1,x2]:line(x,featurey,x,y+1 if y>featurey else y-1,.12,color=GRAY)
 line(x1,y,x2,y,.15);arrow(x1,y,1,0);arrow(x2,y,-1,0)
 text((x1+x2)/2,y+1.5,label,2.8,align='center')
def dimv(y1,y2,featurex,x,label):
 for y in [y1,y2]:line(featurex,y,x-1 if x<featurex else x+1,y,.12,color=GRAY)
 line(x,y1,x,y2,.15);arrow(x,y1,0,1);arrow(x,y2,0,-1)
 c.saveState();c.translate(x-1.6,(y1+y2)/2);c.rotate(90);text(0,0,label,2.8,align='center');c.restoreState()
def leader(a,b,label):
 line(*a,*b,.15);dx=b[0]-a[0];dy=b[1]-a[1];ln=math.hypot(dx,dy)
 if ln:arrow(*a,dx/ln,dy/ln)
 text(b[0]+1,b[1]+1,label,2.7)
def lines(x,y,ss,size=3,step=5):
 for i,s in enumerate(ss):text(x,y-i*step,s,size)
def table(x,y,widths,rows,rowh=7,size=2.8):
 total=sum(widths)
 for i,row in enumerate(rows):
  yy=y-i*rowh
  if i==0:
   c.setFillColorRGB(.92,.95,.97);c.rect(x,yy-rowh,total,rowh,stroke=0,fill=1)
  xx=x
  for w,s in zip(widths,row):
   text(xx+2,yy-rowh+2.2,s,size,bold=i==0);line(xx,yy,xx,yy-rowh,.12,color=GRAY);xx+=w
  line(xx,yy,xx,yy-rowh,.12,color=GRAY);line(x,yy,x+total,yy,.12,color=GRAY)
 line(x,y-len(rows)*rowh,x+total,y-len(rows)*rowh,.12,color=GRAY)
def page(n,title,part,scale='AS SHOWN'):
 c.saveState();c.scale(mm,mm)
 c.setLineWidth(.35);c.setStrokeColorRGB(*BLUE);c.rect(10,10,400,277)
 text(18,277,'IR360  /  MECHANICAL MANUFACTURING',4.5,True)
 text(18,269,title,3.5)
 text(402,278,'REV A',4,True,align='right')
 text(402,270,'PROTOTYPE - FIRST ARTICLE REQUIRED',2.6,True,align='right')
 line(10,263,410,263)
 line(10,34,410,34)
 text(16,25,part,3.7,True);text(16,17,'PROCESS: FFF   |   MATERIAL: PETG   |   UNITS: mm',2.7)
 text(245,25,'SCALE: '+scale,2.8);text(245,17,'PRINT A3 AT 100%. DO NOT SCALE DIMENSIONS.',2.4)
 text(402,25,f'SHEET {n} / 5',3,True,align='right');text(402,17,'2026-10-19',2.7,align='right')
def end():c.restoreState();c.showPage()
def view(name,x,y,s=1,hidden=False,centered=True):
 sets=G['views'][name]
 # FreeCAD default projection for +/-Y has vertical on projected -X.
 def mappt(p):
  if name.endswith('_front'):return (p[1],-p[0])
  if name.endswith('_iso'):
   a=math.radians(-60);return (p[0]*math.cos(a)-p[1]*math.sin(a),p[0]*math.sin(a)+p[1]*math.cos(a))
  return (p[0],p[1])
 pts=[mappt(p) for e in sets[0]+sets[1] for p in e]
 mid=((min(p[0] for p in pts)+max(p[0] for p in pts))/2,(min(p[1] for p in pts)+max(p[1] for p in pts))/2) if centered else (0,0)
 order=[2,3,0,1] if hidden else [0,1]
 for i in order:
  for edge in sets[i]:
   path([(x+s*(mappt(p)[0]-mid[0]),y+s*(mappt(p)[1]-mid[1])) for p in edge],.13 if i>=2 else .24,color=GRAY if i>=2 else BLUE,dash=[1.4,.8] if i>=2 else None)
 return lambda X,Y:(x+s*(X-mid[0]),y+s*(Y-mid[1]))
def section(name,x,y,s=1,zbase=0):
 # Exact BRep section at Y=0. Connect each section edge in wire order.
 for wire in G['sections'][name]:
  remaining=[list(e) for e in wire];poly=remaining.pop(0)
  while remaining:
   p=poly[-1];idx=min(range(len(remaining)),key=lambda i:min(math.dist(p,remaining[i][0]),math.dist(p,remaining[i][-1])))
   edge=remaining.pop(idx)
   if math.dist(p,edge[-1])<math.dist(p,edge[0]):edge.reverse()
   assert math.dist(p,edge[0])<.05
   poly+=edge[1:]
  pts=[(x+s*a,y+s*(b-zbase)) for a,b in poly]
  path(pts,.25,close=True,fill=True)
  c.saveState();p=c.beginPath();p.moveTo(*pts[0])
  for q in pts[1:]:p.lineTo(*q)
  p.close();c.clipPath(p,stroke=0,fill=0)
  xmin=min(a for a,b in pts);xmax=max(a for a,b in pts);ymin=min(b for a,b in pts);ymax=max(b for a,b in pts)
  h=ymax-ymin
  for k in range(int((xmax-xmin+h)/2)+2):
   a=xmin-h+2*k;line(a,ymin,a+h,ymax,.09,color=(.60,.65,.68))
  c.restoreState()
def axes(x,y,r=44):
 line(x-r,y,x+r,y,.12,color=GRAY,dash=[5,1,1,1]);line(x,y-r,x,y+r,.12,color=GRAY,dash=[5,1,1,1])

def heading(x,y,s):text(x,y,s,3.4,True)

# 1. Assembly overview and mechanical bill of materials.
page(1,'Assembly and material specification','IR360-ASSY-A  |  ENCLOSURE ASSEMBLY','ISOMETRICS NTS')
view('Base_iso',90,188,1.5);view('Lid_iso',231,193,1.55)
text(90,114,'01  BASE',3.5,True,align='center');text(231,127,'02  LID',3.5,True,align='center')
heading(306,247,'ASSEMBLED ENVELOPE')
lines(306,239,['Outside diameter: 78.0 ±0.3','Plastic body height: 30.4 ±0.4','Screw heads may project above lid.','','PCB: nominal Ø55 × 1.6','PCB underside Z = 7.4 (REF)','PCB upper face Z = 9.0 (REF)'],3,5.5)
heading(306,183,'MATERIAL / FINISH')
lines(306,175,['Base + lid: PETG filament','Colour: black, both parts','Filament nominal Ø1.75','Use one supplier and grade.','As-printed matte finish.','No coating over optical ports.'],2.9,5.5)
heading(20,103,'MECHANICAL BILL OF MATERIALS')
table(20,97,[16,72,137,18,117],[['Item','Part / description','Material / size','Qty','Process / requirement'],['01','IR360-BASE-A','Black PETG','1','FFF; finish pilot holes and tap'],['02','IR360-LID-A','Black PETG','1','FFF; finish screw clearance holes'],['03','Lid screw','M3 × 0.5 × 10, pan head, steel','4','Head Ø6.0 max; verify selected screw'],['04','PCB screw','M3 × 0.5 × 6, nylon','2','Nylon head must clear PCB copper'],['05','IR360 PCB assembly','Existing ESP32 carrier assembly','1','Reference hardware; not supplied here']],7,2.7)
text(20,47,'First article: print coupon, check actual PCB / connectors, then qualify the full enclosure before repeat production.',3,True)
end()

# 2. Base plan and section.
page(2,'Base: mounting pattern, datums and section A-A','IR360-BASE-A  |  BASE','1.6:1')
x,y,s=94,187,1.6
view('Base_top',x,y,s,centered=False);axes(x,y,68)
text(x+70,y+1,'+X',2.7);text(x+4,y+64,'+Y',2.7)
text(x+3,y-62,'-Y / C',2.7)
line(x-67,y,x+67,y,.45,dash=[7,1,1,1]);text(x-70,y+3,'A',3.2,True);text(x+68,y+3,'A',3.2,True)
dimh(x-39*s,x+39*s,y,253,'Ø78.0 ±0.3')
dimh(x-17*s,x+17*s,y,113,'34.00 ±0.20 (REF)')
text(x,103,'TOP VIEW - LOOKING INTO BASE',3,True,align='center')
section('Base',94,48,1.6)
text(94,97,'SECTION A-A  /  Y = 0',3,True,align='center')
dimv(48,48+28*1.6,94-39*1.6,18,'28.0 ±0.2')
leader((94-17*1.6,48+7.4*1.6),(70,80),'PCB seat Z = 7.40 ±0.15')
heading(210,249,'DATUMS / MEASUREMENT ORIGIN')
lines(210,241,['A: outside bottom plane, Z = 0.','B: axis of inner Ø74 cylindrical wall; avoid bosses.','C: cable-exit median plane; cable exit points toward -Y.','Origin: B intersect A. X/Y follow the plan view.','Coordinates specify finished hole axes, relative to B / C.'],2.9,5.5)
heading(210,204,'FINISHED BASE REQUIREMENTS')
table(210,197,[76,115],[['Feature','Requirement'],['Main cavity (between bosses)','Ø74.00 +0.20 / -0.00'],['Floor thickness','2.40 ±0.20'],['Wall thickness','2.0 nominal; controlled by Ø78 / Ø74'],['PCB seat above inside floor','5.0 nominal; seat Z controls'],['PCB post diameter (2 places)','Ø6.0 ±0.3'],['PCB tapped holes (2 places)','M3 × 0.5; usable thread 4.5 min'],['PCB pilot in CAD','Ø2.6; blind to floor, do not break through'],['Lid boss diameter (4 places)','Ø7.4 ±0.3'],['Lid tapped holes (4 places)','M3 × 0.5; usable thread 9.0 min'],['Lid pilots in CAD','Ø2.6 × 11.0 deep from top'],['Lid seating rim height','28.0 ±0.2 relative to A']],7,2.7)
heading(210,100,'HOLE AXIS COORDINATES - mm')
a=(37-3.7+1.2)/math.sqrt(2)
table(210,94,[75,38,38,40],[['Pattern','X','Y','Tolerance'],['PCB (2 holes)','-17 / +17','0','±0.10 each'],['Lid (4 holes)','±24.395','±24.395','±0.10 each']],7,2.7)
lines(210,64,['All four X/Y sign combinations apply to lid holes.','Lid bolt circle Ø69.0 (REF); 45°, 135°, 225°, 315°.','Datums are inspection references; no ISO tolerance class implied.'],2.7,5)
end()

# 3. Openings and exact cutter axis schedule.
page(3,'Base: cable exit, receiver port and eight emitter apertures','IR360-BASE-A  |  OPENING DETAILS','FRONT 1.8:1; PROFILE 3:1')
x,y,s=100,150,1.8
view('Base_front',x,y,s,centered=False)
# Front projection transform is (X, Z); source CAD remains in assembly coordinates.
text(x,138,'FRONT VIEW - LOOKING FROM -Y TOWARD +Y',3,True,align='center')
dimh(x-7*s,x+7*s,150+27*s,213,'14.0 +0.3 / -0.0')
# Receiver width is specified in the rectangular-port requirements below.
dimv(150,150+23.5*s,x-7*s,19,'Cable centre Z = 23.5 ±0.2')
dimv(150,150+14.7*s,x+5*s,182,'Receiver centre Z = 14.7 ±0.2')
heading(20,111,'RECTANGULAR PORTS')
lines(20,103,['Cable exit: 14.0 (+0.3/0) wide × 7.0 (+0.3/0) high.','Receiver: 10.0 (+0.3/0) wide × 8.0 (+0.3/0) high.','Both centred on X = 0 ±0.2; cut fully through the -Y wall.','Cable exit is for a cable, not a panel-mounted USB socket.','Remove support residue; leave no strings across openings.'],2.9,5.5)
heading(20,64,'PORT GEOMETRY')
lines(20,56,['LED apertures are defined by axis schedule and tangent profile.','Non-dimensioned curved intersections follow the STEP model.','Eight openings are distinct; do not substitute equal radial copies.'],2.8,5.5)
heading(217,249,'EMITTER APERTURE PROFILE')
x,y,s=272,208,3
r=6.2;h=r/math.sqrt(2)
pts=[(x+s*r*math.cos(math.radians(a)),y+s*r*math.sin(math.radians(a))) for a in range(135,406,3)]
pts += [(x,y+s*2*h),(x-s*h,y+s*h)]
path(pts,.3,close=True);axes(x,y,25)
dimh(x-r*s,x+r*s,y,180,'12.4 +0.3 / -0.0')
leader((x+s*h,y+s*h),(307,227),'45° roof sides ±1°')
lines(317,210,['Lower arc R6.20 nominal','Axis Z = 12.50 ±0.20','Width controls arc diameter','Apex Z = 21.268 (REF)','Min Z = 6.300 (REF)'],2.8,5.2)
text(217,166,'Profile lies normal to each aperture axis. Dimensions control tool profile.',2.65)
heading(217,155,'EMITTER AXES - TOP VIEW COORDINATES')
rows=[['LED','X at board centre','Y at board centre','Direction °']]
comps={o['reference']:o for o in PCB['components']}
for i in range(1,9):
 p=comps[f'D{i}']['center'];rows.append([f'D{i}',f'{p["x"]:.3f}',f'{p["y"]:.3f}',f'{22.5+45*(i-1):.1f}'])
table(217,149,[20,58,58,48],rows,7,2.7)
lines(217,77,['Axis direction measured counter-clockwise from +X toward +Y.','Each line passes through the listed X/Y point at Z = 12.50.','Cut outward to exterior. Axis location ±0.20; direction ±1°.','Decimal coordinates define CAD intent; stated tolerances apply.','Check all eight real LEDs align before final assembly.'],2.7,5.2)
end()

# 4. Lid top and underside, dimensions, material section.
page(4,'Lid: seating lip, screw clearance and ventilation','IR360-LID-A  |  LID','PLAN 1.4:1; SECTION 1.8:1')
view('Lid_top',88,190,1.4,centered=False);axes(88,190,58)
view('Lid_bottom',242,190,1.4,centered=False)
text(88,126,'TOP VIEW - OUTSIDE FACE',3,True,align='center')
text(242,126,'UNDERSIDE VIEW',3,True,align='center')
dimh(88-39*1.4,88+39*1.4,190,252,'Ø78.0 ±0.3')
line(88-58,190,88+58,190,.4,dash=[7,1,1,1]);text(26,193,'B',3,True);text(148,193,'B',3,True)
heading(320,249,'HOLES - 4 PLACES')
lines(320,241,['CAD through pilot: Ø3.4.','Finish Ø3.60 +0.20 / 0.','Counterbore: Ø6.40 +0.20 / 0.','Counterbore depth: 1.20 ±0.15.','Axis coordinates: X/Y = ±24.395.','Each axis coordinate ±0.10.','All four sign combinations.','Match base orientation on assembly.'],2.7,5.5)
heading(320,185,'VENTS - 4 PLACES')
lines(320,177,['Slot width: 1.6 +0.3 / 0.','Slot length: 11.0 +0.3 / 0.','Centres X: -6, -2, +2, +6.','Slot extends Y = +7 to +18.','Centre Y = +12.5.','Location ±0.2; full through lid.','Lettering: IR 360, depth 0.4 ±0.2.'],2.7,5.5)
section('Lid',99,64,1.8,zbase=25.6)
text(99,91,'SECTION B-B  /  Y = 0',3,True,align='center')
dimh(99-36.65*1.8,99+36.65*1.8,64,48,'Locating lip Ø73.30 +0.00 / -0.20')
leader((99+39*1.8,64+3.6*1.8),(177,81),'Roof 2.40 ±0.20')
heading(215,112,'LID DATUMS / SEATING FIT')
lines(215,104,['D: underside roof seating plane (assembled Z = 28.0).','E: outside Ø78 axis. F: vent-pattern median plane, toward +Y.','Lid coordinate origin: E intersect D; X/Y align to base.','Lip projection below D: 2.40 ±0.15; radial thickness: 1.6 ±0.2.','Lip local boss reliefs follow STEP; nominal radial relief 0.4.','Minimum diametral clearance: 74.00 - 73.30 = 0.70.','Maximum diametral clearance: 74.20 - 73.10 = 1.10.','Radial clearance range: 0.35 to 0.55. Do not force lid closed.','Finish clearance holes to drawing; STL remains the nominal printed pilot.'],2.8,5.4)
end()

# 5. Manufacturing requirements and inspection.
page(5,'Manufacturing notes and first-article inspection','IR360-MFG-A  |  PROCESS AND ACCEPTANCE','NTS')
heading(20,248,'PROPOSED FINISHED-PART TOLERANCES')
table(20,240,[72,105],[['Unspecified requirement','Tolerance / acceptance'],['Linear dimensions up to 100 mm','±0.30 mm'],['Angles','±1°'],['Base bottom flatness','0.30 mm total variation'],['Base rim flatness','0.20 mm total variation'],['Lid seating plane flatness','0.20 mm total variation'],['PCB post seat coplanarity','0.15 mm max height difference'],['Sharp edges / burrs','Remove burrs; break 0.2 max'],['Optical apertures','No strands or supports remaining']],7,2.8)
lines(20,167,['Explicit feature tolerances override this table.','These are design requirements, not measured printer accuracy.','Supplier must confirm capability or propose local finishing.','Dimensions refer to clean, conditioned, finished parts.','Inspect at room temperature after at least 24 h cooling.'],2.9,5.5)
heading(20,128,'PRINT / FINISH SEQUENCE')
lines(20,120,['1. Print the existing fit coupon before the full enclosure.','2. PETG: start with 0.4 nozzle, 0.2 layers, four walls, 20% infill.','3. Base prints floor-down; lid prints outside-face-down.','4. Make the two PCB posts and four lid bosses locally solid.','5. Clean openings and mating surfaces; remove elephant foot.','6. Finish holes to stated dimensions, then tap M3 × 0.5.','7. PCB blind holes: stop at inside floor; no outside breakout.','8. Verify usable thread: lid 9.0 min; PCB 4.5 min.','9. Tighten by hand. Establish screw torque on a sample first.'],2.85,5.5)
heading(220,248,'FIRST-ARTICLE INSPECTION / HOLD POINT')
table(220,240,[12,83,85],[['No.','Check','Method / acceptance'],['01','Ø78 / Ø74 / Ø73.3','Calipers; limits on sheets 2 / 4'],['02','Height / floor / seats','Depth gauge; stated limits'],['03','Hole axis locations','Calipers or jig; ±0.10 each'],['04','Seating-plane flatness','Surface plate / feeler gauge'],['05','Lid screw clearance','Gauge Ø3.6 minimum'],['06','Tapped hole engagement','Chosen screws; no stripping'],['07','Lid seating and alignment','Sits fully; all four screws fit'],['08','PCB fit with nylon screws','No stress or head/copper contact'],['09','USB cable / receiver','Actual parts fit with lid closed'],['10','IR and Wi-Fi operation','Functional test with lid fitted']],7,2.7)
heading(220,151,'RELEASE CONDITIONS')
lines(220,143,['Status: Rev A prototype; not released for volume production.','No actual enclosure has yet been printed or measured.','Electronics are simplified envelopes, not supplier-certified models.','Verify actual component heights, LED bends and cable clearance.','Record measured results and agreed print profile before repeats.','Use the same PETG grade for the approved build and repeat parts.','Changes of material or process require a new fit check.'],2.85,5.5)
heading(220,95,'MODEL / DRAWING CONTROL')
lines(220,87,['STEP controls non-dimensioned geometry. Drawing controls limits.','STL is for printing; check units = mm and scale = 100%.','CAD lettering and curved aperture intersections follow STEP.','CAD source and exported geometry are unchanged by this package.','Material reference: Prusa Knowledge Base, PETG (accessed 2026-10-19).'],2.7,5.5)
text(220,56,'https://help.prusa3d.com/article/petg_2059',2.5)
c.linkURL('https://help.prusa3d.com/article/petg_2059',(220,54,398,59),relative=1)
end();c.save()
# Numeric inspection schedule and traceability.
checks=[
 ['Base','Outer diameter',78,77.7,78.3,'mm'],['Base','Main cavity diameter',74,74,74.2,'mm'],
 ['Base','Height',28,27.8,28.2,'mm'],['Base','Floor',2.4,2.2,2.6,'mm'],
 ['Base','PCB seat Z',7.4,7.25,7.55,'mm'],['Lid','Outer diameter',78,77.7,78.3,'mm'],
 ['Lid','Lip outside diameter',73.3,73.1,73.3,'mm'],['Lid','Roof thickness',2.4,2.2,2.6,'mm'],
 ['Lid','Lip projection',2.4,2.25,2.55,'mm'],['Lid','Finished clearance hole',3.6,3.6,3.8,'mm'],
 ['Lid','Counterbore diameter',6.4,6.4,6.6,'mm'],['Lid','Counterbore depth',1.2,1.05,1.35,'mm']]
with (ROOT/'IR360-inspection-plan.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['part','feature','nominal','lower_limit','upper_limit','unit','measured','pass_fail']);w.writerows([r+['',''] for r in checks])
manifest={'revision':'A','status':'PROTOTYPE - FIRST ARTICLE REQUIRED','cad_sha256':G['cad_sha256'],'parameters_sha256':hashlib.sha256((ROOT.parent/'parameters.json').read_bytes()).hexdigest(),'pdf_sha256':hashlib.sha256(PDF.read_bytes()).hexdigest(),'pages':5,'units':'mm','material':'Black PETG; supplier/grade to be recorded at first article','clearance_radial_limits_mm':[.35,.55],'postprocessing':'Tap six printed pilots M3x0.5; finish four lid screw clearance holes to 3.60 +0.20/-0.00','physical_fit_verified':False}
(ROOT/'evidence/drawing-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(PDF)
