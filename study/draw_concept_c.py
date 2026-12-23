"""Annotated site and section drawings, grounded in the embedded CAD site linework
and native slab geometry. The CAD registration is approximate, not survey control."""
import json, math, numpy as np
from pathlib import Path
from xml.sax.saxutils import escape
out=Path('web/public/assets/concept-c')
site=[(-11,-13),(-19,41),(-17,139),(-3,151),(11,155),(112,155),(112,117),(190,117),(190,-107),(64,-107),(64,-13)]
f=json.load(open('faces.json'))
# page model-space mapper
S=3.9; ox=220; oy=755
def xy(p):return (ox+p[0]*S,oy-p[1]*S)
def pts(p):return ' '.join(f'{a:.1f},{b:.1f}' for a,b in map(xy,p))
parts=[]
def add(s):parts.append(s)
def pg(p,fill,stroke='#59665e',sw=1,opacity=1):add(f'<polygon points="{pts(p)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" stroke-linejoin="round"/>')
def rec(x1,y1,x2,y2,fill,stroke='none',sw=1):pg([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],fill,stroke,sw)
def ln(a,b,stroke='#47584c',sw=1.5,dash=''):ax,ay=xy(a);bx,by=xy(b);add(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{stroke}" stroke-width="{sw}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')
def text(x,y,t,size=14,fill='#28352e',weight='400',anchor='start'):
 add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" font-family="Arial,sans-serif">{escape(t)}</text>')
def label(p,t,size=15,fill='#28352e',weight='700'):
 x,y=xy(p);text(x,y,t,size,fill,weight,'middle')
def dot(p,r,color,stroke='none'):
 x,y=xy(p);add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="{stroke}" stroke-width="1.2"/>')
def curve(ps,stroke='#d7c7a4',sw=7):
 a,b,c,d=map(xy,ps);add(f'<path d="M{a[0]} {a[1]} C{b[0]} {b[1]} {c[0]} {c[1]} {d[0]} {d[1]}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"/>')
def badge(p,n):
 dot(p,13,'#a84f2f','#ffffff');x,y=xy(p);text(x,y+5,n,13,'#ffffff','700','middle')
def leader(p,page_x,page_y,n,lines):
 x,y=xy(p);add(f'<path d="M{x} {y} L{page_x-10 if page_x>x else page_x+115} {page_y-7} L{page_x-10 if page_x>x else page_x+115} {page_y-7}" stroke="#617163" stroke-width="1.25" fill="none"/>')
 badge(p,n);text(page_x,page_y,lines[0],16,'#a84f2f','700')
 for i,line in enumerate(lines[1:]):text(page_x,page_y+(i+1)*17,line,13,'#344039')
# Extract true original site linework from SketchUp's imported DWG group; source axes rotated 180.
a=np.array(json.load(open('embedded_cad_edges.json')));sel=(a[:,:,0]>=-640).all(1)&(a[:,:,0]<=-420).all(1)&(a[:,:,1]>=-265).all(1)&(a[:,:,1]<=25).all(1)
a=-a[sel,:,:2]+[-442.4,-85.5]
# retain furniture and original details to useful drawing scale, filter tiny segments
length=np.linalg.norm(a[:,1]-a[:,0],axis=1)
a=a[length>.22]
# deduplicate edges after rounding
a=np.round(a,2);a=np.unique(a.reshape(-1,4),axis=0).reshape(-1,2,2)
print('registered CAD edges',len(a))
# save standalone measured linework as vector, registration provisional
g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="85 70 1000 1180"><rect x="85" y="70" width="1000" height="1180" fill="#fffdf6"/><g fill="none" stroke="#383d38" stroke-width=".6">']
for edge in a:
 p,q=map(xy,edge);g.append(f'<path d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}"/>')
g.append('</g></svg>');(out/'registered-cad.svg').write_text(''.join(g))
# Proposed site diagram – clear, layered and labeled.
add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1370" role="img" aria-labelledby="t"><title id="t">Concept C site strategy — raised courts, covered joints and entry plaza</title>')
add('<rect width="1200" height="1370" fill="#f8f7f0"/>')
text(48,55,'KEPZ  /  CONCEPT C',16,'#a84f2f','700')
text(48,96,'Campus ground & terrace strategy',33,'#27372e','700')
text(48,123,'Source CAD registered approximately to existing slab coordinates  •  model axes, not true north',15,'#69746a')
# Underlay, actual proposed site outline.
pg(site,'#e5e6db','#878e81',1.6)
# show CAD (subtle) as true linework only in margins, overlay not exact.
add('<g stroke="#839083" stroke-width=".5" opacity=".26" fill="none">')
for edge in a:
 p,q=map(xy,edge)
 # only within drawing; source road info visible around proposal
 if min(p[0],q[0])<95 or max(p[0],q[0])>1065 or min(p[1],q[1])<130 or max(p[1],q[1])>1210:continue
 add(f'<path d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}"/>')
add('</g>')
surface='#f4ead6';raised='#d3b78a';lawn0='#a8bb8d';lawn4='#728f60';water='#63aeb9';roof='#ece8dc';edge='#454e47'
# Datum +4' areas, concept ramps and stairs.
rec(-8,-8,63,21,surface);rec(14,45.4,63,59.42,raised,'#806846',1);rec(1,39,14,59.42,raised,'#806846',1)
rec(5.2,1,15.3,17,water,'#387985',1.5);rec(5.2,19,15.3,34,water,'#387985',1.5)
rec(27,21,34,45.4,'#e6d4b0','#8f7958',1.2)
rec(36,34.2,62,45.4,'#d1b891','#876d4e',1)
for i in range(8):ln((36,34.2+i*1.4),(62,34.2+i*1.4),'#8a7355',.9)
rec(-8,-8,3,34,lawn0);rec(43,-6,62,8,lawn0)
rec(24.28,91.12,61.3,132.94,raised,'#806846',1)
rec(67,91.12,101,132.94,surface,'#c6b797',.8)
rec(30,95,55.8,121,lawn4);rec(71.2,96,99,122,lawn0)
rec(61.3,91.12,67,123,'#d1b891','#876d4e',.8)
for i in range(8):ln((61.3+i*5.7/8,91.12),(61.3+i*5.7/8,123),'#816c4e',.7)
rec(61.3,124,85,129.3,'#e6d4b0','#8f7958',.8)
rec(61.3,129.3,101,132.94,raised)
curve([(30,107),(43,105),(42,120),(56,120)],'#e3d4b4',8)
curve([(71,109),(82,109),(84,97),(97,99)],'#f4ead6',8)
curve([(77,121),(84,118),(91,119),(97,113)],'#f4ead6',8)
rec(92.66,35.18,145.14,67.5,raised,'#806846',1);rec(92.66,73.2,145.14,101.85,surface,'#c6b797',.8)
rec(98,40,137.8,63,lawn4);rec(99,77,137,98,lawn0)
rec(94,67.5,137.1,73.2,'#d1b891','#876d4e',.8)
for i in range(8):ln((94,67.5+i*5.7/8),(137.1,67.5+i*5.7/8),'#816c4e',.7)
rec(137.3,67.5,142.05,91.9,'#e6d4b0','#8f7958',.8)
rec(142.1,67.5,145.14,101.85,raised)
curve([(98,50),(109,46),(118,63),(137,58)],'#e3d4b4',8);curve([(99,91),(114,90),(121,78),(137,80)],'#f4ead6',8)
# sports to grade
rec(112,-92,164,-17,'#decdb3','#909a82',1);rec(116,-84,160,-20,lawn0,'#6a8658',1)
rec(116.8,-83,159.2,-21,'none','#fff9ed',1.8);ln((116.8,-52),(159.2,-52),'#fff9ed',1.8)
dot((138,-52),5.8*S,'none','#fff9ed')
rec(125,-83,151,-73,'none','#fff9ed',1.4);rec(125,-31,151,-21,'none','#fff9ed',1.4)
rec(66,-105,83,-76,'#bb7952','#a0694b',1);rec(68.4,-102.5,80.6,-78.5,'none','#fff9ed',1.4);ln((68.4,-90.5),(80.6,-90.5),'#fff9ed',1)
for x1,y1,x2,y2 in [(68,-71,83,-57),(69,-52,83,-38),(86,-72,105,-57),(86,-52,105,-38),(66,-34,105,-14)]:
 rec(x1,y1,x2,y2,lawn0,'#849a73',.8)
# native building roof footprint only, derived from actual extracted faces
for idx in [1452,2430,3050,2924,2954,2994]:
 p=[v[:2] for v in f[idx]['loops'][0]];pg(p,roof,edge,1.8)
# Make underside links visibly different and show rooftop terrace on commons.
rec(34,62,59.5,87,'#e0d1b2','#897756',1)
for x in range(36,58,2):ln((x,66),(x,80),'#ad754d',1.4)
# planted capped joints and terrace
for n,x1,y1,x2,y2 in [('1',13.50,132.90,24.28,144.52),('2',14.07,74.66,31.50,91.12),('3',145.14,29.9,158.86,35.6)]:
 rec(x1-.55,y1-.68,x2+.55,y2+.68,'#ad5537','#f6e8d1',2.1)
 badge(((x1+x2)/2,(y1+y2)/2),n)
# tree symbols in proposed positions
for x,y in [(-3,0),(-3,14),(-3,29),(48,0),(58,1),(20,49),(57,51),(5,50),(35,101),(48,114),(37,117),(76,103),(90,114),(95,101),(104,45),(119,57),(132,48),(108,82),(128,89),(116,95),(181,-30),(181,-50),(181,-70),(181,-90),(184,20),(182,43),(181,67),(180,95),(-5,99),(-5,126)]:
 dot((x,y),9,'#52734e','#dbe4cf')
# labels on zones, callouts to left/right. 
label((44,128),'PUBLIC COURT',14,'#314633');label((45,125),'+4′',14,'#314633')
label((84,118),'PUBLIC COURT',13);label((84,114),'±0′',14)
label((119,61),'SEMI-PUBLIC',13,'#314633');label((119,57),'+4′',14,'#314633')
label((118,98),'SEMI-PUBLIC',13);label((118,94),'±0′',14)
label((42,48),'UPPER PLAZA +4′',12,'#534126')
label((39,4),'ARRIVAL ±0′',13,'#534126')
label((138,-53),'SPORTS FIELD',12,'#f7f4e9')
label((46,72),'ROOF TERRACE',11,'#63482f')
# directional ramp arrows along axes
add('<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6Z" fill="#75573c"/></marker></defs>')
for p,q in [((30.5,23),(30.5,43.5)),((83,126.7),(63.2,126.7)),((139.5,90.4),(139.5,69.2))]:
 x,y=xy(p);x2,y2=xy(q);add(f'<path d="M{x} {y} L{x2} {y2}" stroke="#75573c" stroke-width="2.3" fill="none" marker-end="url(#arrow)"/>')
# margin annotations with legible page-level text.
leader((10,24),26,600,'P',['ENTRY PLAZA','Reflecting pools','surface → +4′'])
leader((30.5,35),26,685,'R',['SLOPED ROUTE','~24.4 m run','nominal 1:20'])
leader((65,102),24,318,'A',['PUBLIC COURT','social steps','two levels'])
leader((119,70),1008,415,'B',['SEMI-PUBLIC','quiet garden','steps & ramp'])
# Geometry annotations below roof and source context.
text(26,230,'COVERED JUNCTIONS',13,'#a84f2f','700')
text(26,249,'1  Triple-height lower void',11,'#3a463c')
text(26,266,'2  Double-height lower void',11,'#3a463c')
text(26,283,'3  Double-height lower void',11,'#3a463c')
# footer legend
add('<rect x="30" y="1206" width="1140" height="132" rx="4" fill="#efeee4"/>')
for i,(col,name) in enumerate([(surface,'Surface paving ±0′'),(raised,'Paved terrace +4′'),(lawn0,'Surface landscape'),(lawn4,'Raised landscape'),(water,'Reflecting water'),('#ad5537','Capped hinge')]):
 x=52+(i%3)*375;y=1236+(i//3)*31;add(f'<rect x="{x}" y="{y-13}" width="25" height="17" fill="{col}" stroke="#8a8e7d"/>');text(x+36,y,name,14,'#344039')
text(52,1318,'Concept proposal — courtyard division, connection locations and dimensions await Raffia’s validation.',13,'#6d766b')
add('</svg>');(out/'landscape-strategy.svg').write_text(''.join(parts))
# Section(s) diagram: measured +4′ datum and nominal ramp run, conceptual height of voids.
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760"><rect width="1200" height="760" fill="#f8f7f0"/>']
def t(x,y,s,size=15,c='#354239',weight='400'):
 svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}">{escape(s)}</text>')
def l(x1,y1,x2,y2,c='#4b6650',w=1.4,dash=None):
 svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def r(x,y,w,h,fill,st='none'):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{st}"/>')
t(42,43,'KEPZ / LEVELS & COVERED HINGES',14,'#a84f2f','700');t(42,82,'Architecture in section',31,'#27372e','700')
t(42,110,'Concept diagrams, not measured CAD sections  •  datum change 4′ = 1,219 mm',15,'#617163')
# section 1
t(42,157,'01  ENTRY + COURTYARD DATUM',17,'#a84f2f','700');t(42,180,'Surface arrival → sloped accessible approach and social steps → building platform',13)
# plot y=306 ground, 266 upper; exaggerated vertical
l(45,306,1150,306,'#695d4f',2);l(45,266,1150,266,'#a84f2f',1,'6 5')
t(44,299,'±0′',15,'#4e644e','700');t(44,259,'+4′',15,'#a84f2f','700')
r(122,294,160,12,'#64aeb7');r(105,289,17,17,'#baa98e');r(282,289,17,17,'#baa98e')
t(128,284,'REFLECTING POOL',12,'#475d5a','700')
r(300,306,30,16,'#d9c4a0')
svg.append('<path d="M330 306 L740 266 L740 322 L330 322 Z" fill="#d8c19d" stroke="#8c7559"/>')
t(431,287,'24.4 m sloped run (nominal 1:20)',14,'#655238','700');r(740,266,200,56,'#d3b78a','#8c7559')
r(940,178,182,144,'#d3d6c9','#4d5d53');r(940,178,182,12,'#f1eae0');r(955,190,31,76,'#79908b');r(1000,190,31,76,'#79908b');r(1045,190,31,76,'#79908b')
l(933,266,1122,266,'#a84f2f',3);t(780,253,'RAISED PAVEMENT',13,'#70583f','700');t(952,163,'ACADEMIC MASS',13,'#344036','700')
# section2 courtyard split
t(42,388,'02  BOTH COURTYARDS',17,'#a84f2f','700');t(42,411,'Approx. half raised pavement / planted terrace, half surface level; transition zone is usable seating.',13)
l(45,519,1150,519,'#695d4f',2);l(45,479,1150,479,'#a84f2f',1,'6 5')
r(100,479,380,40,'#d3b78a');r(145,473,275,6,'#779061')
# stair descending 8 risers
for i in range(8):r(480+i*19,479+i*5,19,40-i*5,'#bda17c','#8a745a')
r(632,514,432,5,'#b0c397')
t(190,464,'+4′   RAISED HALF',14,'#70583f','700');t(480,465,'8 risers × ≈152 mm',12,'#70583f')
t(750,500,'±0′   SURFACE HALF',14,'#486443','700');t(720,545,'Parallel ramp in plan provides continuous step-free route.',12,'#657267')
# section3 hinges shown with diagram
t(42,594,'03  MASS INTERLOCKS',17,'#a84f2f','700')
t(42,617,'Intermediate terrace and solid upper cap subdivide the notch; no continuous sky-open slot.',13)
for i,(title,void) in enumerate([('J1','TRIPLE HEIGHT'),('J2','DOUBLE HEIGHT'),('J3','DOUBLE HEIGHT')]):
 x=55+i*390;r(x,637,55,91,'#e0dfd4','#748073');r(x+195,637,55,91,'#e0dfd4','#748073')
 r(x+54,642,142,9,'#fdfaf2','#8c7559')
 r(x+54,681,142,7,'#d3b78a','#8c7559')
 for j in range(5):r(x+55+j*6,652,3,76,'#b96d47')
 l(x+56,728,x+195,728,'#927d5e',1.5)
 t(x+71,670,title+'  CAPPED',12,'#a84f2f','700');t(x+65,710,void,11,'#344039','700')
svg.append('</svg>');(out/'levels-and-hinges.svg').write_text(''.join(svg))
