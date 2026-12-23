"""Annotated conceptual geometry diagrams, derived from next study coordinates."""
import json,html,math
from pathlib import Path
root=Path('web/public/assets/next-study')
class Sheet:
 def __init__(self,w,h,title,sub):
  self.w=w;self.h=h;self.e=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#f7f3e9"/><defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto"><path d="M0 0L8 3L0 6Z" fill="#8c5036"/></marker><pattern id="shade" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M0 9L9 0" stroke="#a56c46" stroke-width="1.5"/></pattern></defs>']
  self.text(34,37,'KEPZ TECH UNIVERSITY  /  RAFIA AFROZ',13,'#975b43','bold');self.text(34,82,title,33,'#26352d','bold');self.text(34,111,sub,15,'#536156')
 def text(self,x,y,t,size=14,color='#26352d',weight='normal',anchor='start'):
  self.e.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(str(t))}</text>')
 def r(self,x,y,w,h,fill,stroke='#928477',sw=.7):
  if w>0 and h>0:self.e.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def l(self,x,y,x2,y2,c='#8c5036',sw=1.5,arrow=False,dash=False):
  self.e.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{sw}"'+(' marker-end="url(#arrow)"' if arrow else '')+(' stroke-dasharray="6 4"' if dash else '')+'/>')
 def circ(self,x,y,r,fill):
  self.e.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#596c4d" stroke-width=".8"/>')
 def save(self,p):p.write_text(''.join(self.e)+'</svg>')
for name,title in [('P2','Interlocking landscape'),('P3','Academic amphitheatre')]:
 d=json.loads((root/name/'plaza-layout.json').read_text());P=d['datum'];sc=9.4;ox=120;oy=914
 sh=Sheet(1210,1090,title+' / plan','Concept plan from the generated geometry · model coordinates, not surveyed north')
 def pt(x,y):return ox+sc*x,oy-sc*y
 def rr(x1,y1,x2,y2,f,s='#948574',w=.7):x,y=pt(x1,y2);sh.r(x,y,(x2-x1)*sc,(y2-y1)*sc,f,s,w)
 def lab(x,y,t,sz=13,clr='#36433b'):sh.text(*pt(x,y),t,sz,clr,'bold','middle')
 rr(14.07,59.42,63,78,'#c2b7a7');lab(38.5,72,'COMMONS / ENTRY WING',14)
 palette=['#efe6d2','#e6d7b9','#d9c9a5','#d0bb92','#c8ae86']
 stair=d['stairSpecs'];prev=-8
 for i,(x1,x2,a,b,z,z2) in enumerate(stair):
  rr(-7.4,prev,52.5,a,palette[round(z/P*4)])
  rr(-7.4,a,52.5,b,palette[round(z2/P*4)])
  n=round((z2-z)/(P/8))
  for j in range(n):
   yy=a+(b-a)*j/n;rr(x1,yy,x2,yy+(b-a)/n,'#9e9076','#655d54',1)
  lab((x1+x2)/2,a-.5,f'+{int(round(z2/P*4))} ft ↑',13,'#83543a');prev=b
 rr(-7.4,prev,52.5,59.42,palette[4])
 rr(53,-8,60.4,59.42,'#f3ecd9')
 for i,(a,b) in enumerate(zip(d['rampStarts'],d['rampEnds'])):
  rr(53,a,60.4,b,'#e5d8b8','#857d6c',1)
  u,v=pt(56.7,a+.7);x,y=pt(56.7,b-.7);sh.l(u,v,x,y,arrow=True)
 for a,b,c,e,z in d['poolSpecs']:
  rr(a,c,b,e,'#5c9292','#37636a',1.2)
 for a,b,c,e,z in d['gardens']:
  rr(a,b,c,e,'#8fa675','#6d7e5b',1.1);x,y=pt((a+c)/2,(b+e)/2);sh.circ(x,y,min(2.5,(c-a)/2)*sc,'#76935f')
  rr(a,b-.75,c,b-.05,'#89543a')
 for a,b,c,e,z in d['shelters']:
  rr(a,b,c,e,'url(#shade)','#89543a',2)
 rr(27.5,49.2,61.5,59.42,'url(#shade)','#925a42',2)
 lab(44.3,56,'ENTRY CANOPY',12,'#83543a')
 if name=='P3':
  rr(20,-3.7,41,3,'#a78f68');lab(30.5,.5,'EVENT PLATFORM',11)
  for y in [11.1,13.1,15.1]:rr(20.6,y,41,y+.86,'#89543a')
  for y in [29.2,31.3]:rr(30.4,y,41.8,y+.82,'#89543a')
 # Section alignment core clear staircase, P3 east aisle rather than seat blocks.
 xsec=35 if name=='P2' else 42.3
 u,v=pt(xsec,-8);x,y=pt(xsec,59.42);sh.l(u,v,x,y,'#7a492f',1.5,False,True)
 lab(xsec,-7,'A',14);lab(xsec,58,'A′',14)
 for x,y,t in [(29,5,'LOWER FORUM'),(39,50,'UPPER FORUM')]:lab(x,y,t,13)
 # Sidebar
 notes=[('A / Arrival','Lower gathering surface at ±0 ft.'),('B / Stepped landscape','Four paired rises, shifting from left to right.' if name=='P2' else 'Two groups of four risers; a middle forum.'),('C / Water','Independent shallow reflecting basins. No path crosses water.'),('D / Student rooms','Tree and seat-wall islands, shaded dry pavilions.'),('E / Step-free route','4 × 6.096 m runs, nominal 1:20; landings.'),('F / Threshold','Upper terrace meets the +4 ft building datum.')]
 yy=180
 for hd,desc in notes:
  sh.text(815,yy,hd,17,'#95573e','bold')
  import textwrap
  for j,l in enumerate(textwrap.wrap(desc,38)):sh.text(815,yy+24+j*20,l,14,'#536156')
  yy+=113
 sh.text(43,1027,'LEGEND',13,'#95573e','bold')
 for i,(f,l) in enumerate([('#5c9292','Water'),('#8fa675','Planting'),('#89543a','Seat wall'),('#9e9076','Steps'),('#e5d8b8','Ramp')]):
  sh.r(135+i*147,1011,20,20,f);sh.text(162+i*147,1027,l,13)
 sh.text(43,1072,'Concept only. Confirm site registration, entry levels, clearances, water safety, hydraulics and drainage.',14,'#536156');sh.save(root/name/'plaza-plan.svg')
 # longitudinal sections exact rise lengths, vertical exaggeration for clarity
 sh=Sheet(1210,720,title+' / sections','Longitudinal A–A′ through dry route, separate graded promenade · vertical scale exaggerated')
 sx=13.7;ox=108;sz=113
 def xx(y):return ox+(y+8)*sx
 def profile(baseline,sp):
  for a,b,z,z2 in sp:
   poly=f'{xx(a)},{baseline} {xx(a)},{baseline-z*sz} {xx(b)},{baseline-z2*sz} {xx(b)},{baseline}'
   sh.e.append(f'<polygon points="{poly}" fill="#cbb496" stroke="#806a51" stroke-width="1"/>')
  sh.l(xx(-8),baseline,xx(59.42),baseline,'#596357',1.4)
 def datum(y,xxp,z):sh.text(xxp,y-z*sz-14,f'+{int(round(z/P*4))} ft' if z else '±0 ft',14,'#8f5034','bold')
 sp=[];prev=-8;z=0
 for x1,x2,a,b,z,z2 in stair:
  sp.append((prev,a,z,z))
  n=round((z2-z)/(P/8))
  for j in range(n):a1=a+(b-a)*j/n;b1=a+(b-a)*(j+1)/n;h=z+(j+1)*(z2-z)/n;sp.append((a1,b1,h,h))
  prev=b;z=z2
 sp.append((prev,59.42,P,P))
 sh.text(34,157,'01 / DRY STAIR SECTION',17,'#95573e','bold');profile(360,sp);datum(360,xx(-6),0);datum(360,xx(50),P)
 for i,(_,_,a,b,z,z2) in enumerate(stair):sh.text(xx((a+b)/2),384,str(round((z2-z)/(P/8)))+' risers',12,'#536156','normal','middle')
 sh.text(34,426,'02 / STEP-FREE APPROACH',17,'#95573e','bold')
 sp=[];prev=-8
 for i,(a,b) in enumerate(zip(d['rampStarts'],d['rampEnds'])):
  z=i*P/4;z2=(i+1)*P/4;sp.append((prev,a,z,z));sp.append((a,b,z,z2));prev=b
 sp.append((prev,59.42,P,P));profile(633,sp);datum(633,xx(-6),0);datum(633,xx(50),P)
 sh.text(43,683,'Eight 152.4 mm conceptual risers total · 4 ft datum; separate ramp 24.384 m sloping run + intermediate landings.',14,'#536156')
 sh.text(43,706,'Proposed grade geometry only; detailed access, edge protection and drainage need coordination.',13,'#536156')
 sh.save(root/name/'plaza-section.svg')
# Comparative courtyard split section and all five hinge profiles, diagrammatic.
sh=Sheet(1210,800,'Two courtyards, two characters','Sections derived from proposed level bands; vertical exaggeration, landscaping schematic')
for i,(title,left,right,a,b,end) in enumerate([('Public court','Raised dry event forum','Surface garden and seating',24.28,61.3,101.0),('Semi-public court','Raised study terraces','Surface study garden',35.18,67.5,101.85)]):
 base=380+i*305;sx=11.3;xo=95;h=95
 sh.text(34,145+i*305,title,22,'#95573e','bold')
 sh.text(34,174+i*305,left+'  /  '+right,15,'#536156')
 def X(n):return xo+(n-a)*sx
 sh.r(X(a),base-h,X(b)-X(a),h,'#cfbc99')
 for j in range(8):
  st=b+j*5.7/8;hh=h*(8-j)/8;sh.r(X(st),base-hh,sx*5.7/8,hh,'#bd9e76')
 sh.r(X(b+5.7),base-5,X(end)-X(b+5.7),5,'#d5c9ad')
 sh.text(X(a)+9,base-h-13,'+4 ft',15,'#8c5036','bold');sh.text(X(end)-55,base-17,'±0 ft',15,'#8c5036','bold')
 sh.text(X(b)+4,base+22,'8 risers',12,'#536156')
 for x,z in [(a+10,h),(a+24,h),(b+12,0),(end-6,0)]:
  px=X(x);sh.l(px,base-z-6,px,base-z-75,'#766149',4);sh.circ(px,base-z-88,30,'#88a275')
 sh.l(80,base,X(end)+40,base,'#596357',1.5)
 sh.text(34,base+47,'Separate graded connection retained at courtyard edge (not in this section).',14,'#536156')
sh.text(34,780,'CAD-to-slab registration and court designation are approximate; verify against original plans and survey.',14,'#536156');sh.save(root/'P2'/'courtyard-sections.svg')
import gzip
junc=json.load(gzip.open(root/'P2'/'geometry.bin','rt'))['junctions']
sh=Sheet(1400,800,'Completed outlines / inhabitable interlocks','Concept elevation-section studies of proposed caps and intermediate decks. No additional enclosed floor area claimed.')
for i,j in enumerate(junc):
 left=30+i*272;base=660;w=236;sc=14.2;top=j['top'];height=top*sc
 sh.text(left,165,j['id']+' / '+['NW tower','West commons','Tower east','East elbow','Student wing'][i],16,'#95573e','bold')
 sh.r(left,base-height,20,height,'#a15b38','#75492f');sh.r(left+w-20,base-height,20,height,'#a15b38','#75492f')
 sh.r(left,base-height,w,10,'#c1ad8f','#75492f')
 for q in j['div']:
  y=base-q*sc;sh.r(left+20,y,w-40,5.5,'#b5a589','#75492f')
  sh.text(left+26,y-8,f'+{q:.1f} m*',12,'#536156')
  sh.l(left+56,y-20,left+160,y-20,'#8c5036',1.7,True)
 for y in [base-12,base-height+38]:sh.l(left+50,y,left+w-50,y,'#7f816e',1.2,True)
 sh.text(left+22,base+22,'+4 ft campus datum',12,'#536156')
 sh.text(left+22,base-height-9,f'Roof +{top:.1f} m*',13,'#8c5036','bold')
 sh.text(left+20,704,'Covered void retained',13,'#536156')
sh.text(34,756,'* Heights relative to raised building datum. Exterior caps complete the geometric silhouette; arrows indicate intended circulation, not confirmed corridor access.',14,'#536156')
sh.text(34,780,'Verify junction floor connections, structural support, clear heights, rain protection, fire separation and egress with Rafia’s native floor plans.',14,'#536156');sh.save(root/'P2'/'interlock-sections.svg')
