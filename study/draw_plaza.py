import json, html, math
from pathlib import Path
out=Path('web/public/assets/rising-forum')
d=json.load(open(out/'plaza-layout.json'));levels=d['levels'];ends=d['rampEnds'];starts=d['rampStarts'];pools=d['poolSpecs'];P=d['datum']
# Diagrams are constructed from exact coordinates used in proposal geometry.
S=10.2;OX=125;OY=1050
p=['<svg xmlns="http://www.w3.org/2000/svg" width="1450" height="1220" viewBox="0 0 1450 1220"><rect width="1450" height="1220" fill="#f7f3e9"/>']
def text(x,y,t,size=17,color='#24322c',weight='normal',anchor='start'):
 p.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(t)}</text>')
def xy(x,y):return OX+S*x,OY-S*y
def rect(x1,y1,x2,y2,f,stroke='#9c8d78',sw=.7):
 x,y=xy(x1,y2);p.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{(x2-x1)*S:.2f}" height="{(y2-y1)*S:.2f}" fill="{f}" stroke="{stroke}" stroke-width="{sw}"/>')
def polyline(ps,col,w=1,dash=''):
 p.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in [xy(*q) for q in ps])}" stroke="{col}" fill="none" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def circle(x,y,r,col,stroke='#596b47'):
 a,b=xy(x,y);p.append(f'<circle cx="{a}" cy="{b}" r="{r*S}" fill="{col}" stroke="{stroke}" stroke-width=".8"/>')
def label(x,y,t,size=13,anchor='middle',color='#354039',weight='bold'):text(*xy(x,y),t,size,color,weight,anchor)
def arrow(a,b,col='#7e3b27'):
 x,y=xy(*a);xx,yy=xy(*b);p.append(f'<path d="M{x},{y} L{xx},{yy}" stroke="{col}" stroke-width="2.2" fill="none" marker-end="url(#arr)"/>')
def note(n,x,y,title,body):
 a,b=xy(x,y);p.append(f'<circle cx="{a}" cy="{b}" r="13" fill="#915031" stroke="#fff" stroke-width="1.5"/>');text(a,b+5,str(n),13,'white','bold','middle')
 # simple note list aligned at right
 yy=271+(n-1)*123
 p.append(f'<circle cx="900" cy="{yy-5}" r="13" fill="#915031"/>');text(900,yy,str(n),13,'#fff','bold','middle');text(925,yy,title,21,'#2d3c32','bold')
 for j,l in enumerate(body):text(925,yy+29+j*23,l,16,'#536156')
p.append('<defs><marker id="arr" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto-start-reverse"><path d="M0,0 L9,3 L0,6 Z" fill="#7e3b27"/></marker><pattern id="canopy" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M0 9L9 0" stroke="#ac7255" stroke-width="1.7"/></pattern></defs>')
text(48,45,'KEPZ TECH UNIVERSITY / RAFIA AFROZ',15,'#975b43','bold')
text(48,93,'The Rising Forum',40,'#24322c','bold')
text(48,126,'Entry plaza | conceptual site plan derived from the D2 slab model and registered CAD approach',17,'#576256')
text(48,155,'Datum: surface ±0′  →  raised mass +4′ (1.2192 m). Model axes, not surveyed north.',16,'#596b60')
# surrounding academic wing schematic footprint faithful to slab extent at entry-facing edge
rect(14.07,59.42,62.48,78.3,'#d1c7b7','#6e675b',1.1)
label(38,71.7,'ACADEMIC / COMMONS WING',17)
label(38,68.0,'D2 · INTERLOCKING PLANES',13,color='#8f543c')
# deck datum color scheme; draw broad terraces, main rises, and paving.
basecolors=['#ece3cf','#e4d5b7','#dac8a5','#d0b994','#c7ab86']
edges=[-8]+ends+[59.42]
for i in range(5):
 y0,y1=edges[i],edges[i+1];rect(-7.2,y0,63.0,y1,basecolors[i],'#a58d6f',1)
 label(44,y0+(y1-y0)*.48,f'+{i}′' if i else '±0′',13,color='#7e5b3d')
 if i<4:
  for j in range(2):
   yy=ends[i]-1.2+j*.6;rect(21,yy,49,yy+.6,'#b09b7b','#5d5a50',1)
  rect(17.6,ends[i]-1.2,20.85,ends[i],'#b38761','#88755c')
  rect(49.15,ends[i]-1.2,52.1,ends[i],'#b38761','#88755c')
# upper connection to native footprint, canopy dotted fill
rect(27.5,49.2,61.5,59.42,'url(#canopy)','#9b583c',2.2)
label(44.8,54.6,'CIVIC ENTRY CANOPY',14,color='#814c32')
# dry accessible ramp, align landings with level changes
rect(53,8,60.4,15.2,'#f1eadb');rect(53,ends[-1],60.4,59.42,'#eddfc7')
for i,(a,b) in enumerate(zip(starts,ends)):
 rect(53,a,60.4,b,'#ede3c9','#807d65',1.2)
 arrow((56.7,a+1),(56.7,b-1),'#7e3b27')
 if i<3:rect(53,b,60.4,starts[i+1],'#cbbd9e','#807d65',1.1)
# paving datum strips across main axial band
for x in (22.2,47.8):polyline([(x,-7.9),(x,47.3)],'#8e7f63',1.5,'7 6')
# water; separate shallow basins, dry promenades
for x1,x2,y1,y2,z in pools:
 rect(x1,y1,x2,y2,'#a39177','#6e675a',1)
 rect(x1+.30,y1+.30,x2-.30,y2-.30,'#568b8a','#216b70',1.1)
for i in range(1,len(pools)):
 rect(11.4,pools[i-1][3],14.8,pools[i][2],'#7caaab','#41787a',.6)
# actual planted pockets and shaded edge.
rect(-7,-6.5,0,15.5,'#a2ae84');rect(52.1,-6.5,62.5,6.9,'#a2ae84')
for x,y,r in [(-3.5,-2,3.1),(-3.4,8,2.8),(56.7,0,3.1),(60,4.5,2.4)]:circle(x,y,r,'#8ba574')
for i,(x1,x2,y1,y2,z) in enumerate(pools):
 if i==0:continue
 rect(-6.6,y1+.2,4.9,y2-.23,'#a5b18a')
 if i!=2:
  rect(-3.5,y1+.8,3.0,y2-.8,'#80a16d');circle(.15,(y1+y2)/2,2.6,'#789762')
 rect(17.2,y1+.5,17.85,y2-.6,'#895436')
 rect(3.4,y1+.55,6.15,y1+1.17,'#895436')
 rect(5.53,y1+1.17,6.15,y1+3.2,'#895436')
# pavilion canopy and shaded seating
rect(-6.6,29.1,5.0,37.6,'url(#canopy)','#895436',1.7)
label(-.8,33.6,'SHADE',11,color='#78452f')
for i in range(4):
 y0=edges[i] if i else 9.0;y1=ends[i]-1.25
 if y1-y0>2.2:
  rect(49.45,y0+.45,50.2,y1-.40,'#895436')
  rect(50.6,y0+.75,52.25,y1-.60,'#95a579')
rect(-5.8,52.2,7.4,58.8,'#a5b18a')
for x,y in [(-2.2,54.5),(5,56.3)]:circle(x,y,2.8,'#82a06f')
rect(17.2,52.3,23.5,52.96,'#895436')
rect(9.5,52.25,15.7,52.87,'#895436')
rect(9.5,52.87,10.12,55.3,'#895436')
# Section marker, distinct from movement arrows.
polyline([(36,-8),(36,59.42)],'#4c534c',1.4,'6 5')
label(36,-7.4,'A',14);label(36,58.7,'A′',14)
label(34,5.8,'ARRIVAL FORUM',18);label(34,3.8,'OPEN EVENT / MEETING SPACE',11)
label(35.2,15.8,'CEREMONIAL STAIR',15)
# Exact dimensions read from rendered geometry, not construction docs.
a,b=xy(21,13.4);c,e=xy(49,13.4);p.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{e}" stroke="#756346" stroke-width="1.3"/>')
label(35,12.2,'28 m nominal clear stair width',12,color='#765d41',weight='normal')
# numbered diagram anchors and descriptive column
note(1,35,0,'Arrival forum',['A generous surface-level civic court.','Keep the center open for events,','informal meetings and orientation.'])
note(2,34,35,'Processional ascent',['Four paired rises and long landings.','Eight conceptual risers × 152.4 mm','reach the +4′ level.'])
note(3,13,29,'Water spine',['A wider reflecting basin at arrival','collects from the upper stepped basins','and short conceptual spillways.'])
note(4,0,34,'Student rooms',['Trees, planted pockets, timber-edged','seat walls and a shaded open pavilion','form places to pause beside the water.'])
note(5,56.7,27,'Graded dry promenade',['Four 6.096 m runs at nominal 1:20;','three level intermediate landings.','7.4 m concept width, rails shown.'])
note(6,45,55,'Building threshold',['The +4′ upper arrival plane flows','into D2’s expanded entry canopy','and original mass footprint.'])
# legend and scale bar
for i,(f,tx) in enumerate([('#568b8a','Water'),('#a5b18a','Planted terrace'),('#895436','Seat wall'),('#b09b7b','Stair'),('#eddfc7','Ramp')]):
 x=65+i*166;p.append(f'<rect x="{x}" y="1150" width="21" height="21" fill="{f}" stroke="#6b6b57"/>');text(x+29,1166,tx,15)
text(65,1200,'Concept only — CAD registration, grades, accessibility, drainage, water-edge safety and structure to be verified by Rafia.',15,'#58635b')
text(900,1038,'LEVEL CHANGE',16,'#975b43','bold');text(900,1070,'0.000  /  0.305  /  0.610  /  0.914  /  1.219 m',16)
text(900,1100,'Four quarter-rise terraces. Full-building datum unchanged.',15,'#58635b')
p.append('</svg>');(out/'plaza-plan.svg').write_text(''.join(p))
# SECTION: true horizontal lengths and vertically exaggerated elevation to clarify the 1.219m rise.
p=['<svg xmlns="http://www.w3.org/2000/svg" width="1450" height="870" viewBox="0 0 1450 870"><rect width="1450" height="870" fill="#f7f3e9"/>']
text(48,45,'KEPZ / THE RISING FORUM',14,'#975b43','bold')
text(48,87,'A four-foot ascent, not one grand flight.',35,'#24322c','bold')
text(48,115,'Longitudinal concept sections through stair, water spine and separate graded promenade. Vertical scale exaggerated.',16,'#596b60')
sx=17.1;xx0=100;zScale=85
def xx(y):return xx0+(y+8)*sx
def zz(base,z):return base-z*zScale
def section_label(y,title,sub):
 text(48,y,title,17,'#8e5035','bold');text(410,y,sub,15,'#526056')
def rectsect(a,b,z,h,base,f):
 p.append(f'<rect x="{xx(a):.2f}" y="{zz(base,z+h):.2f}" width="{(b-a)*sx:.2f}" height="{h*zScale:.2f}" fill="{f}" stroke="#7a6a59" stroke-width=".65"/>')
def level_lines(base):
 for z,lab in [(0,'±0′'),(P,'+4′')]:
  y=zz(base,z);p.append(f'<line x1="{xx(-8)-20}" y1="{y}" x2="{xx(63)}" y2="{y}" stroke="#9c755b" stroke-width="1" stroke-dasharray="5 5"/>');text(xx(63)+7,y+5,lab,14,'#885237','bold')
section_label(162,'01 / CEREMONIAL STAIR','Eight 152.4 mm conceptual risers in four pairs, separated by broad landings.')
base=312
for i in range(5):
 a,b=edges[i],edges[i+1];h=levels[i];end=b-1.2 if i<4 else b
 if h>0:rectsect(a,end,0,h,base,'#d4bc99')
 p.append(f'<line x1="{xx(a)}" y1="{zz(base,h)}" x2="{xx(end)}" y2="{zz(base,h)}" stroke="#6c5b44" stroke-width="2.8"/>')
 if i<4:
  for j in range(2):rectsect(end+j*.6,end+(j+1)*.6,0,h+(j+1)*P/8,base,'#b9a17b')
level_lines(base)
text(xx(5),zz(base,0)-15,'ARRIVAL',13,'#5b6858','bold');text(xx(26),zz(base,P/4)-14,'SOCIAL LANDINGS',13,'#5b6858','bold');text(xx(48.5),zz(base,P)-12,'UPPER PLAZA',13,'#5b6858','bold')
# building and canopy at +4'
rectsect(59.42,63.0,P,1.24,base,'#b87554')
text(xx(60),zz(base,P+1.3)-6,'MASS',11,'#8a4c31','bold')
section_label(366,'02 / WATER SPINE','Shallow reflecting basins step with the landscape; spillways remain outside the main pedestrian route.')
base=516
for idx,(x1,x2,a,b,z) in enumerate(pools):
 if z>0:rectsect(a,b,0,z,base,'#d4bc99')
 rectsect(a,b,z,.13,base,'#528584')
 rectsect(a,a+.3,z,.29,base,'#837964');rectsect(b-.3,b,z,.29,base,'#837964')
 if idx>0:
  la=pools[idx-1][3];lo=pools[idx-1][4]+.13;hi=z+.13
  p.append(f'<path d="M{xx(a)},{zz(base,hi)} L{xx(a)},{zz(base,lo)} L{xx(la)},{zz(base,lo)}" fill="none" stroke="#4b8b90" stroke-width="3.0"/>')
level_lines(base);text(xx(3),zz(base,.13)-32,'LOWER REFLECTING BASIN',14,'#376f73','bold')
text(xx(26),zz(base,2*P/4)-24,'RISING BASINS',14,'#376f73','bold')
section_label(574,'03 / GRADED PROMENADE','4 × 6.096 m sloping runs at nominal 1:20; three 1.8 m intermediate level landings.')
base=744
pts=[(-8,0),(starts[0],0)]
for i,(a,b) in enumerate(zip(starts,ends)):
 pts.extend([(a,levels[i]),(b,levels[i+1])])
pts.append((59.42,P))
coords=[(xx(y),zz(base,z)) for y,z in pts];path=' '.join(f'{x:.1f},{y:.1f}' for x,y in [(xx(-8),base)]+coords+[(xx(59.42),base)])
p.append(f'<polygon points="{path}" fill="#d9c8a7" stroke="#7f6d50" stroke-width="1.2"/>')
level_lines(base)
text(xx(16),zz(base,.1)-16,'1:20',13,'#6c5b44','bold');text(xx(23),zz(base,P/4)-16,'LANDING',12,'#6c5b44','bold')
text(48,817,'No step-free movement uses the ceremonial stairs or water channel. Confirm gradients, crossfalls, landings, rails and slip resistance.',15,'#596b60')
text(48,843,'Hydraulic concept only: recirculation, basin depth, monsoon overflow, drainage, filtration and public safety require detailed design.',15,'#596b60')
p.append('</svg>');(out/'plaza-section.svg').write_text(''.join(p))
