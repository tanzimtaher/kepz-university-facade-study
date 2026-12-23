"""KEPZ design C — layered learning terraces, based on native slab geometry.
CAD site plan embedded in AFROZ.skp is registered approximately via a 180° rotation
and translation; slab model is the authority for the building shell.
All additions are concept geometry, not structural or accessibility certification."""
import bpy, math, json, base64, os, gzip, random, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from array import array
from collections import defaultdict
rng=random.Random(36)
P=1.2192 # 4 ft above surface
data=json.load(open('geometry.json')); faces=json.load(open('faces.json'))
out=Path('web/public/assets/concept-c');out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
# Distinct material families, warm academic palette.
colors={'ivory':(.91,.88,.80),'white':(.98,.965,.91),'concrete':(.83,.82,.77),'stone':(.72,.69,.60),
'brick':(.57,.235,.135),'bricklight':(.74,.36,.22),'copper':(.43,.27,.14),'timber':(.43,.25,.12),'screen':(.78,.46,.26),
'glass':(.13,.23,.25),'glasslight':(.26,.40,.41),'dark':(.095,.13,.13),'metal':(.26,.28,.25),
'ground':(.61,.63,.57),'pave':(.74,.68,.58),'pavelight':(.86,.80,.69),'stair':(.69,.62,.52),
'grass':(.32,.43,.22),'grass2':(.42,.52,.27),'soil':(.24,.26,.15),'leaf':(.27,.43,.19),'leaf2':(.42,.54,.24),
'leaf3':(.18,.32,.17),'water':(.17,.48,.53),'pooltile':(.39,.58,.58),'whitepaint':(.94,.95,.86),'trunk':(.25,.16,.09),
'person1':(.23,.33,.44),'person2':(.70,.42,.25),'person3':(.30,.38,.22),'person4':(.63,.62,.50),'skin':(.53,.32,.20)}
gr=defaultdict(lambda:[[],[]]); names=defaultdict(list); serial=0
def poly(v,fs,k):
 global serial
 serial+=1
 # Original source slabs are first; model coordinates are unaltered other than datum shift.
 shift=(0,0,0) if serial==1 else (((serial*17)%71)*.00023,((serial*29)%73)*.00023,((serial*37)%79)*.00032)
 g=gr[k];i=len(g[0]);g[0].extend(tuple(float(q)+shift[j] for j,q in enumerate(p)) for p in v);g[1].extend(tuple(i+j for j in f) for f in fs)
def box(x,y,z,w,d,h,k,dx=1,dy=0,nx=0,ny=1):
 if min(w,d,h)<.0001:return
 v=[(x+u*w/2*dx+s*d/2*nx,y+u*w/2*dy+s*d/2*ny,z+zz*h/2) for zz in [-1,1] for u,s in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 poly(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def rect(x1,y1,x2,y2,z0,z1,k): box((x1+x2)/2,(y1+y2)/2,(z0+z1)/2,x2-x1,y2-y1,z1-z0,k)
def prism(ps,z0,z1,k):
 n=len(ps);v=[(p[0],p[1],z) for z in (z0,z1) for p in ps]; poly(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],k)
def cyl(x,y,z0,z1,r,k,n=10):
 p=[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)];prism(p,z0,z1,k)
def line(a,b,z,w,k,h=.035):
 dx=b[0]-a[0];dy=b[1]-a[1];d=math.hypot(dx,dy)
 if d>1e-5:box((a[0]+b[0])/2,(a[1]+b[1])/2,z,d,w,h,k,dx/d,dy/d,-dy/d,dx/d)
def slope(x1,y1,x2,y2,zstart,zend,k,along='y'):
 # solid wedge. Elevation is top surface at low/high coordinate.
 ps=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
 v=[(*p,-.02) for p in ps]+[(*p,zstart+(zend-zstart)*((p[1]-y1)/(y2-y1) if along=='y' else (p[0]-x1)/(x2-x1))) for p in ps]
 poly(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def rail(a,b,z1,z2,k='metal',spacing=2.5,ht=1.08):
 # visually represent guardrail, post spacing conceptual
 n=max(1,math.ceil(math.dist(a,b)/spacing))
 for i in range(n+1):
  t=i/n;x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t;z=z1+(z2-z1)*t
  box(x,y,z+ht/2,.07,.07,ht,k)
 # rectangular top beam between variably sloping heights
 p=Vector((a[0],a[1],z1+ht));q=Vector((b[0],b[1],z2+ht));d=q-p;mid=(p+q)/2
 direction=d.normalized(); side=Vector((-direction.y,direction.x,0)).normalized()*.038;up=direction.cross(side).normalized()*.038
 vs=[tuple(v+s*side+t*up) for v in (p,q) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]];poly(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def garden(x1,y1,x2,y2,z,k='grass'):
 rect(x1,y1,x2,y2,z+.008,z+.075,k)
def bench(x,y,z,w=3,axis='x'):
 if axis=='x':
  rect(x-w/2,y-.3,x+w/2,y+.3,z+.42,z+.54,'timber')
  for a in (-w*.38,w*.38):rect(x+a-.13,y-.22,x+a+.13,y+.22,z,z+.42,'stone')
 else:
  rect(x-.3,y-w/2,x+.3,y+w/2,z+.42,z+.54,'timber')
  for a in (-w*.38,w*.38):rect(x-.22,y+a-.13,x+.22,y+a+.13,z,z+.42,'stone')
def crown(x,y,z,h,r,k):
 n=11;v=[(x,y,z-h*.52),(x,y,z+h*.61)]
 for j,(zz,rr) in enumerate([(-h*.18,r*.86),(h*.22,r)]):
  for i in range(n):
   a=math.tau*i/n+j*.19;rr2=rr*(.79+rng.random()*.37);v.append((x+rr2*math.cos(a),y+rr2*math.sin(a),z+zz+rng.uniform(-.14,.14)))
 fs=[]
 for i in range(n):
  j=(i+1)%n;fs.extend([(0,2+j,2+i),(2+i,2+j,2+n+j,2+n+i),(1,2+n+i,2+n+j)])
 poly(v,fs,k)
def tree(x,y,z=0,h=6.0,r=2.8):
 cyl(x,y,z,z+h*.70,.13 if h<5 else .19,'trunk',8)
 for ox,oy,oz,rr in [(0,0,.76,r),(.45*r,-.24*r,.80,r*.72),(-.5*r,.21*r,.83,r*.74)]:
  crown(x+ox,y+oy,z+h*oz,h*.50,rr,rng.choice(['leaf','leaf2','leaf3']))
def planter(x1,y1,x2,y2,z,h=.45,k='stone'):
 rect(x1,y1,x2,y2,z,z+h,k);rect(x1+.16,y1+.16,x2-.16,y2-.16,z+h,z+h+.035,'soil')
def person(x,y,z,coat=None):
 coat=coat or rng.choice(['person1','person2','person3','person4'])
 h=rng.uniform(1.58,1.82)
 for ox in [-.10,.1]:box(x+ox,y,z+.28,.13,.14,.56,'dark')
 box(x,y,z+.88,.38,.22,.66,coat);cyl(x,y,z+1.18,z+1.46,.12,'skin',7)
 for ox in [-.25,.25]:box(x+ox,y,z+.92,.10,.14,.48,coat)
# Keep existing slabs; entire building datum shifts to 4 ft.
a=array('h');a.frombytes(base64.b64decode(data['proposal']))
vs=[(a[i]/100,a[i+1]/100,a[i+2]/100+P) for i in range(0,len(a),3)]
poly(vs,[tuple(range(i,i+3)) for i in range(0,len(vs),3)],'concrete')
# Site shape and podium footprint. Empty sky roof voids are not a default treatment.
site=[(-11,-13),(-19,41),(-17,139),(-3,151),(11,155),(112,155),(112,117),(190,117),(190,-107),(64,-107),(64,-13)]
prism(site,-.70,-.035,'ground')
# Keep rect sports and edge spaces on grade; exterior paths and raised building plinth.
for idx in [1452,2430,3026,2944,2954,2994]:
 ps=[(v[0],v[1]) for v in faces[idx]['loops'][0]]
 prism(ps,-.025,P-.012,'stone')
# Ground level exterior paths and access
rect(-9,-12,63.5,36.6,-.027,.025,'pave')
rect(64,-105,105,-3,-.02,.03,'pave');rect(107,-106,169,-8,-.02,.03,'pave')
rect(169,-102,176,-6,-.02,.03,'pave');rect(176,-106,189,108,-.02,.03,'grass')
rect(-10,39,-3,144,-.025,.025,'pave')
def curved_path(p0,p1,p2,p3,z,width=2.5,k='pavelight'):
 pts=[]
 for i in range(25):
  t=i/24;u=1-t;pts.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
 for a,b in zip(pts,pts[1:]):
  line(a,b,z+.104,width,k,.045)
  cyl(b[0],b[1],z+.083,z+.125,width/2,k,12)
# ACTUAL ENTRY PLAZA: west/south forecourt, sports-side entry aligned toward courtyard wing.
# Landscape coordinates informed by registered CAD; plaza terracing deliberately revised.
rect(-8,-8,63,21,-.015,.035,'pavelight')
# Raised plaza merges into south face of courtyard wing at y=59.42.
rect(14,45.4,63,59.42,-.015,P,'pavelight')
rect(1,39,14,59.42,-.015,P,'pavelight')
# Surface to +4ft at nominal 1:20. Upper/lower landings separate from ramp.
rect(27,16,34,21,-.015,.035,'pavelight')
slope(27,21,34,45.4,.035,P,'pave','y')
rail((27,21),(27,45.4),.035,P,'metal',3.1,.86);rail((34,21),(34,45.4),.035,P,'metal',3.1,.86)
# Broad steps and social terraces parallel to ramp, intentionally not an alternative to accessible route.
for i in range(8):
 z=P*(i+1)/8
 y1=34.2+i*1.4;rect(36,y1,62,y1+1.4,-.016,z,'stair')
 for x in (40,54):box(x,y1+.05,z+.008,7.8,.08,.016,'whitepaint')
# Upper landing from ramp and steps continues right into academic form; grade paths both sides.
rect(35,45.4,62,59.42,.001,P+.004,'pavelight')
rect(17,21,24,39,-.016,.045,'pave')
rect(17,39,24,45.4,-.016,.045,'pave')
# reflecting basin at arrival: two linked shallow reflecting cells at grade, with edge protection/planting.
for y1,y2 in [(1,17),(19,34)]:
 rect(5.2,y1,15.3,y2,-.02,.31,'pooltile')
 rect(5.65,y1+.45,14.85,y2-.45,.312,.36,'water')
 for x in (5.2,14.85):rect(x,y1,x+.45,y2,.31,.55,'stone')
 for y in (y1,y2-.45):rect(5.2,y,15.3,y+.45,.31,.55,'stone')
# linear stepping bridge crossing the dry gap, not over water.
rect(4.2,17,16.3,19,-.02,.075,'pavelight')
garden(-8,-8,3,34,0);garden(16,-7,23,0,0);garden(43,-6,62,8,0)
for x,y in [(-3,0),(-3,14),(-3,29),(48,0),(58,1)]:
 tree(x,y,0,6.2,2.5)
for x,y in [(20,49),(57,51),(5,50)]:
 planter(x-1.6,y-1.5,x+1.6,y+1.5,P,.46);tree(x,y,P+.47,5.3,2.4)
for x,y,z in [(2,8,0),(2,24,0),(20,48,P),(52,55,P),(43,31,0)]:bench(x,y,z,3.0,'y' if x<5 else 'x')
# Terrace continuity at building front and along public-facing west edge
rect(0,59.42,14.07,74.66,-.01,P,'pave')
rect(14.07,56.8,62.48,59.42,-.01,P,'pavelight')
# Public court (upper / west), half raised paving, half surface; western upper deck meets building at +4'.
rect(24.28,91.12,61.3,132.94,-.015,P,'pavelight')
rect(67.0,91.12,101.0,132.94,-.016,.03,'pave')
garden(30,95.0,55.8,121.0,P,'grass')
garden(71.2,96,99,122,0,'grass2')
curved_path((30,107),(43,105),(42,120),(56,120),P,2.4)
curved_path((71,109),(82,109),(84,97),(97,99),0,2.5)
curved_path((77,121),(84,118),(91,119),(97,113),0,2.4)
# Walkable raised terrace edge. Social steps run over most width, interruption for ramp.
for i in range(8):
 x1=61.3+i*(5.7/8);z=P*(8-i)/8;rect(x1,91.12,x1+5.7/8,123,-.012,z,'stair')
# longitudinal ramp at north end, gently descends to surface.
slope(61.3,124,85.0,129.3,P,.034,'pave','x');rail((61.3,124),(85,124),P,.034,'metal',3,.85);rail((61.3,129.3),(85,129.3),P,.034,'metal',3,.85)
# retain a raised 3m circulation line along tower, connect court to entrance across sides
rect(61.3,129.3,101,132.94,-.012,P,'pavelight');rail((87,129.3),(101,129.3),P,P,'metal',2.8)
rect(24.28,91.12,29.6,132.94,-.011,P+.005,'pavelight')
# Trees and student settings at both levels with permeable lawns.
for x,y,z in [(35,101,P),(48,114,P),(37,117,P),(76,103,0),(90,114,0),(95,101,0)]:tree(x,y,z,6.3,3.0)
for x,y,z in [(33,94,P),(45,123,P),(70,92,0),(97,109,0),(58,113,P)]:bench(x,y,z,3.8,'y' if x in (97,58) else 'x')
# Semi-public courtyard: raised area nearest south wing, surface-level study garden toward connector.
rect(92.66,35.18,145.14,67.5,-.01,P,'pavelight')
rect(92.66,73.2,145.14,101.85,-.015,.026,'pave')
garden(98,40,137.8,63,P,'grass')
garden(99,77,137,98,0,'grass2')
curved_path((98,50),(109,46),(118,63),(137,58),P,2.4)
curved_path((99,91),(114,90),(121,78),(137,80),0,2.4)
# raised path along south/east facade and court edge to connector; protect drop
rect(142.1,67.5,145.14,101.85,-.01,P,'pavelight')
rail((142.1,75),(142.1,100.5),P,P,'metal',2.7)
for i in range(8):
 y1=67.5+i*(5.7/8);z=P*(8-i)/8;rect(94,y1,137.1,y1+5.7/8,-.013,z,'stair')
slope(137.3,67.5,142.05,91.9,P,.035,'pave','y');rail((137.3,67.5),(137.3,91.9),P,.035,'metal',3,.85);rail((142.05,67.5),(142.05,91.9),P,.035,'metal',3,.85)
# Trim landscaped area to leave ramp unobstructed.
for x,y,z in [(104,45,P),(119,57,P),(132,48,P),(108,82,0),(128,89,0),(116,95,0)]:tree(x,y,z,5.7,2.5)
for x,y,z in [(97,43,P),(129,64,P),(98,85,0),(126,75,0)]:bench(x,y,z,3.6,'y' if x<100 else 'x')
# Covered ground-level connections between the two courts: existing elevated central wing preserved.
# Pedestrian promenade through central space. Raised section at entrance and building datum near junctions.
rect(62.5,59.42,91.7,63.5,-.005,P,'pavelight')
rect(91.7,35.18,95.0,91.12,-.010,P,'pave')
rect(101,112.21,110.85,132.94,-.012,P,'pavelight')
# Campus sports field and courts positioned from CAD linework orientation, illustrative grounds.
rect(112,-92,164,-17,-.011,.045,'stone')
rect(116,-84,160,-20,.046,.095,'grass')
def paint_poly(ps,z=.112,w=.15):
 for a,b in zip(ps,ps[1:]+ps[:1]):line(a,b,z,w,'whitepaint',.018)
paint_poly([(116.8,-83),(159.2,-83),(159.2,-21),(116.8,-21)])
line((116.8,-52),(159.2,-52),.112,.15,'whitepaint',.018)
paint_poly([(138+5.8*math.cos(i*math.tau/48),-52+5.8*math.sin(i*math.tau/48)) for i in range(48)])
for y,y2 in [(-83,-73),(-21,-31)]:paint_poly([(125,y),(151,y),(151,y2),(125,y2)])
# spectators' steps beside sports ground
for i in range(4):rect(164+i*1.25,-89,165.25+i*1.25,-18,-.016,.26*(i+1),'stair')
rect(66,-105,83,-76,-.012,.045,'stone');rect(68,-103,81,-78,.045,.085,'bricklight')
paint_poly([(68.4,-102.5),(80.6,-102.5),(80.6,-78.5),(68.4,-78.5)])
line((68.4,-90.5),(80.6,-90.5),.112,.12,'whitepaint',.018)
for x1,y1,x2,y2 in [(68,-71,83,-57),(69,-52,83,-38),(86,-72,105,-57),(86,-52,105,-38),(66,-34,105,-14)]:
 garden(x1,y1,x2,y2,0,'grass2')
for x,y in [(68,-13),(88,-12),(99,-15),(88,-43),(99,-65),(171,-8),(181,-13),(181,-30),(181,-50),(181,-70),(181,-90),(184,20),(182,43),(181,67),(180,95),(-5,99),(-5,126)]:
 tree(x,y,0,6.4,2.6)
# Facade grammar: vary by mass, side and group. No all-over equal grid. 
# glazing is recessed behind continuous bands; alternating solid piers, loggias and staggered screens.
for b in data['bays']:
 x,y,dx,dy,nx,ny,w,z0,z1,t,lvl=b;z0+=P;z1+=P;H=z1-z0
 def add(u,dep,z,ww,dd,hh,k):box(x+u*dx+dep*nx,y+u*dy+dep*ny,z,ww,dd,hh,k,dx,dy,nx,ny)
 # Classify actual geometry face zones
 upper=y>=130.0 and x>=12.5
 west=x<31.5 and y>82.0 and not upper
 commons=(59.0<y<92.0 and x<94) and not west and not upper
 low=y<36.2 and x>88
 east=x>143 and not low
 interior=t in (1,2,5)
 phase=int(math.floor((x*abs(dx)+y*abs(dy))/3.3))
 cluster=(phase//3+lvl//2)%4
 # Exact notches to be covered by new architectural frames. Inside notch no false full glazing.
 notch=((11.9<x<25.8 and 132.0<y<145.7) or (13.5<x<32.5 and 74.0<y<92) or (144.1<x<160.1 and 29.8<y<36.4))
 if notch and t==3:
  add(0,-.22,(z0+z1)/2,w,.34,H,'brick' if lvl%2 else 'ivory')
  continue
 # Opaque wall returns become layered tactile ribs rather than bare ends.
 if t==3:
  add(0,-.10,(z0+z1)/2,w,.30,H,'brick' if (phase+lvl)%3==0 else 'ivory')
  if lvl>0:
   for u in [-w*.29,w*.29]:add(u,.18,(z0+z1)/2,.14,.46,H-.16,'screen')
  continue
 # Ground floor public and semi public arcades; retain continuous shelter with varying infill, not blank strip.
 if lvl==0:
  add(0,-.21,z1-.28,w,.50,.45,'ivory')
  if notch or (interior and phase%5 in (0,1)):
   add(-w*.38,.02,(z0+z1)/2,.42,.56,H,'brick')
  else:
   add(0,-.82,(z0+z1)/2,w-.43,.12,H-.38,'glasslight' if interior else 'glass')
   add(-w*.43,-.03,(z0+z1)/2,.28,.43,H,'ivory')
   add(.0,-.73,(z0+z1)/2,.055,.14,H-.4,'metal')
  continue
 # three primary facade rhythms: taller studio glazing, ribbon windows, textured solar walls
 if upper:
  # tower: grouped 2-storey composition, alternate stacked terraces/screens and large picture windows
  family=cluster
  sill=[.40,.92,.68,.48][family]; head=[.32,.58,.44,.32][family]
 elif commons:
  family=(phase//4+lvl)%3;sill=[.42,.52,.74][family];head=.38
 elif east or low:
  family=(phase//3+(lvl+1)//2)%4;sill=[.48,.76,.45,.92][family];head=.44
 else:
  family=(phase//3+lvl//2+1)%4;sill=[.62,.80,.46,.85][family];head=.48
 glazingH=H-sill-head;gc=(z0+sill+z1-head)/2
 # glass set back, grouped cladding band; white edges selected not heavy grid all around.
 add(0,-.62,gc,w-.09,.13,glazingH,'glasslight' if interior else 'glass')
 add(0,-.06,z0+sill/2,w-.015,.35,sill,'ivory' if family!=3 else 'brick')
 add(0,-.06,z1-head/2,w-.015,.33,head,'white')
 add(-w*.46,-.14,(z0+z1)/2,.22,.47,H,'ivory')
 add(0,-.52,gc,.055,.13,glazingH,'metal')
 if family==0:
  # wide terracotta pier on alternate double-storey bundles and slim blade at edge.
  add(-w*.30,.10,gc,w*.30,.52,glazingH,'brick')
  add(w*.44,.19,gc,.16,1.04,glazingH,'white')
  add(0,.42,z1-.22,w,.92,.18,'white')
 elif family==1:
  # tactile ventilated screen in front of glazing with spaced vertical fins
  for i in range(5):
   u=-w*.42+i*w*.18
   add(u,.23,gc,.13,.86,glazingH,'screen')
  add(0,.29,z1-.13,w,.84,.15,'brick')
 elif family==2:
  # lighter horizontal band; frame every fourth module rather than every window
  add(0,.43,z1-.19,w,1.15,.22,'white')
  if phase%3==0:add(-w*.38,.19,gc,.42,.94,glazingH,'brick')
  add(0,-.50,z0+sill+glazingH*.65,w-.18,.10,.065,'metal')
 else:
  # deep dark loggia with timber toned infill strips
  for u in (-w*.34,w*.32):add(u,.18,gc,.21,1.15,glazingH,'timber')
  add(0,.40,z1-.18,w,1.14,.17,'white')
 # Non-structural rainscreen panel seams subtle.
 if family in (0,2):
  add(w*.12,.13,z0+sill/2,.018,.02,sill-.025,'stone')
# Strong 2-3 storey foreground compositions: interrupted white portals, terracotta screens at ends.
def facade_frame(x,y,z0,z1,w,depth,axis='x',k='white',thick=.72):
 # Frame is outside façade, under-beams and columns surround recessed balconies/glazing.
 if axis=='x':
  box(x,y,z1-thick/2,w,depth,thick,k);box(x,y,z0+thick/2,w,depth,thick,k)
  for xx in [x-w/2+thick/2,x+w/2-thick/2]:box(xx,y,(z0+z1)/2,thick,depth,z1-z0,k)
 else:
  box(x,y,z1-thick/2,w,depth,thick,k,0,1,1,0);box(x,y,z0+thick/2,w,depth,thick,k,0,1,1,0)
  for yy in [y-w/2+thick/2,y+w/2-thick/2]:box(x,yy,(z0+z1)/2,w and thick,depth,z1-z0,k,0,1,1,0)
# Main bar's courtyard face: triple framed bays, asymmetrical in size and levels. Larger student loggias.
for x,w,lo,hi,dep in [(41,24,3.81,11.43,2.5),(74,27,11.43,22.87,2.1),(93,12,0,11.43,2.4)]:
 facade_frame(x,131.7,P+lo,P+hi,w,dep,'x','white',.88)
# Balcony terraces project into courtyard at selected floor levels. Clear guard rails and planter trees.
for x,y,w,z in [(41,130.95,21,7.62),(74,130.8,24,15.24),(74,130.8,24,19.06),(93,131,9,3.81)]:
 zz=P+z;box(x,y,zz-.10,w,3.25,.29,'concrete');rail((x-w/2,y-1.62),(x+w/2,y-1.62),zz,zz,'metal',2.2)
 for xx in [x-w*.30,x+w*.30]:
  planter(xx-.7,y-.6,xx+.7,y+.55,zz,.38,'brick');crown(xx,y,zz+1.1,1.3,.66,'leaf2')
# Upper roof sculptural fins / services screening, not crenellated hospital motif.
for x1,x2 in [(28,48),(70,90)]:
 rect(x1,153.6,x2,154.75,P+30.49,P+31.9,'ivory')
# West wing courtyard side: three-storey and two-storey frames, library/learning balconies.
for y,w,z0,z1 in [(114,20,3.81,15.24),(98.5,11,0,7.62)]:
 facade_frame(25.35,y,P+z0,P+z1,w,2.2,'y','bricklight' if y<100 else 'white',.80)
for y,z,w in [(113,7.62,17),(113,11.43,17)]:
 zz=P+z;box(25.75,y,zz-.1,w,3.2,.28,'ivory',0,1,1,0);rail((27.35,y-w/2),(27.35,y+w/2),zz,zz,'metal',2.6)
# Courtyard wing: an expansive roof learning terrace with shaded pergola and wood-toned ribs.
# Entry gateway tied to the stepped forecourt and the commons wing — 2 storeys, asymmetrical brick return.
facade_frame(45,58.25,P,P+7.62,30.0,2.35,'x','white',.95)
# A deep horizontal canopy extends out from this frame, with an earth-toned soffit.
rect(30.2,54.9,59.8,59.25,P+7.62-.48,P+7.62,'white')
rect(31.1,55.15,58.9,59.2,P+7.62-.59,P+7.62-.48,'timber')
# Tactile end wall as a single large panel rather than another window bay.
for x in [30.8,31.2,31.6,32.0,32.4,32.8,33.2]:
 box(x,57.65,P+3.81,.17,.80,6.25,'screen')
roof=P+11.43
rect(34,62,59.5,87,roof,roof+.12,'pavelight')
rail((33,60),(62,60),roof+.12,roof+.12,'metal',2.3)
rail((62,60),(62,90.5),roof+.12,roof+.12,'metal',2.3)
for x,y in [(36,66),(57,66),(36,80),(57,80)]:box(x,y,roof+2.0,.35,.35,4.0,'brick')
box(46.5,66,roof+4.0,22,1.0,.48,'white');box(46.5,80,roof+4.0,22,1.0,.48,'white')
for x in range(36,58,2):box(x,73,roof+4.36,.20,15.2,.27,'timber')
for x,y in [(38,83),(54,83)]:
 planter(x-1.4,y-1.2,x+1.4,y+1.2,roof,.48,'brick');tree(x,y,roof+.48,2.7,1.25)
for x,y in [(41,71),(50,74),(44,84)]:bench(x,y,roof+.12,3)
# Distinct lower-wing facades: long, horizontal framed student meeting spaces.
for x,w,z0,z1 in [(111,20,3.9624,11.8872),(145,19,0.0,7.9248)]:
 facade_frame(x,36.3,P+z0,P+z1,w,2.25,'x','white',.83)
for y,w,z0,z1 in [(48,18,3.8878,11.6634),(83,23,7.7756,15.5512)]:
 facade_frame(144.0,y,P+z0,P+z1,w,2.35,'y','white',.75)
# textured screen and deep framing on south face; projecting frames are not repeated continuously.
# add south-facing wide mass ribbons to prevent flat elevations.
for x,w,lo,hi in [(111,22,3.9624,11.8872),(143,19,7.9248,15.8496)]:
 # sloped perimeter y ~ (x-91.74)*0.098; axis aligned frames on separate bays
 y=(x-91.74)*.098-1.0
 facade_frame(x,y,P+lo,P+hi,w,2.2,'x','bricklight',.75)
# Three marked interlocking joints. Solid roofs over double/triple-height social voids.
# Each threshold uses a spanning slab and wrap of tactile terracotta ribs; preserve clear void beneath.
junctions=[
 ('J1',13.50,132.90,24.28,144.52,11.43, 'Triple-height learning hinge'),
 ('J2',14.07,74.66,31.50,91.12,7.62, 'Double-height commons hinge'),
 ('J3',145.14,29.90,158.86,35.60,7.9248,'Double-height student hinge')]
for name,x1,y1,x2,y2,level,label in junctions:
 z=P+level; w=x2-x1; d=y2-y1
 # covered accessible deck at top; supported by conceptual edge piers, avoid full blank closure.
 rect(x1-.42,y1-.52,x2+.42,y2+.52,z-.38,z,'white')
 # Terracotta corner pavilions/cheeks at two opposite edges. gap open below roof, not to sky.
 for x,y in [(x1+.5,y1+.52),(x2-.5,y2-.52)]:
  rect(x-.58,y-.58,x+.58,y+.58,P,z-.38,'brick')
 # frame at court-facing side + continuous shade/plinth
 box((x1+x2)/2,y1-.48,z-.65,w+1.3,1.05,.65,'white')
 box(x2+.38,(y1+y2)/2,z-.65,d+1.1,1.05,.65,'white',0,1,1,0)
 # lateral screens occupy ~1/3 of each opening, frame edges without blocking circulation.
 for i in range(5):
  u=(i+1)/6
  yy=y1+u*d*.45
  box(x2+.2,yy,(P+z-.5)/2,.56,.18,z-P-.5,'screen')
 for i in range(4):
  xx=x1+(i+1)/5*w*.42
  box(xx,y1-.28,(P+z-.5)/2,.18,.52,z-P-.5,'screen')
 # continuous terrace guard rails, paving and benches.
 rect(x1+.3,y1+.3,x2-.3,y2-.3,z,z+.045,'pave')
 rail((x1+.34,y1+.34),(x2-.34,y1+.34),z+.045,z+.045,'metal',2.25)
 rail((x2-.34,y1+.34),(x2-.34,y2-.34),z+.045,z+.045,'metal',2.25)
 rail((x1+.34,y1+.34),(x1+.34,y2-.34),z+.045,z+.045,'metal',2.25)
 planter(x1+.65,y2-1.45,x2-.65,y2-.45,z,.40,'brick')
 bench((x1+x2)/2,y2-2.0,z, min(w-2,4.2))
 # covered floor continuing raised datum through joint
 rect(x1,y1,x2,y2,-.01,P-.006,'pavelight')
 # Upper cap completes the interlock in the aerial view. Void is subdivided into inhabited
 # portions by the intermediate terrace (no all-height sky slot).
 upperLevel={'J1':19.2389,'J2':11.43,'J3':15.5512}[name]
 cap=P+upperLevel
 rect(x1-.55,y1-.68,x2+.55,y2+.68,cap-.44,cap,'white')
 # Strong continuous terra-cotta return frames link the two roof levels and visually close the cut edge.
 for x,y in [(x1+.48,y1+.42),(x2-.48,y2-.42)]:
  rect(x-.61,y-.61,x+.61,y+.61,z-.05,cap-.40,'brick')
 # two big solid/porous panels divide the tall gap into smaller-scale student rooms while admitting cross-breeze
 for i in range(6):
  yy=y1+.28+i*d*.12
  box(x2+.41,yy,(z+cap-.4)/2,.68,.22,cap-.4-z,'screen')
 for i in range(5):
  xx=x1+.35+i*w*.105
  box(xx,y1-.39,(z+cap-.4)/2,.20,.64,cap-.4-z,'screen')
 box((x1+x2)/2,y1-.53,cap-.73,w+1.3,1.25,.70,'white')
 box(x2+.47,(y1+y2)/2,cap-.73,d+1.3,1.25,.70,'white',0,1,1,0)
 # Roof deck readable from above, crowned with planted terrace and perimeter guard.
 rect(x1+.55,y1+.55,x2-.55,y2-.55,cap,cap+.06,'pave')
 rail((x1+.42,y1+.42),(x2-.42,y1+.42),cap+.06,cap+.06,'metal',2.5)
 rail((x2-.42,y1+.42),(x2-.42,y2-.42),cap+.06,cap+.06,'metal',2.5)
 if d>8:
  planter(x1+.8,y2-2,x2-.8,y2-.8,cap+.06,.43,'brick')
  for xx in [x1+1.65,x2-1.65]:crown(xx,y2-1.38,cap+1.1,1.4,.68,'leaf2')

# Covered threshold in the south-east side of the main upper bar near the connector, not adding a new occupied building.
rect(105.88,121.36,110.85,132.94,P+7.62-.28,P+7.62,'ivory')
for y in (122.0,132.2):rect(105.8,y-.35,106.5,y+.35,P,P+7.62-.28,'brick')
rail((106,121.7),(106,132.6),P+7.62,P+7.62,'metal',2.6)
# People establish campus use and scale, not detailed population.
for x,y,z in [(21,51,P),(39,56,P),(47,52,P),(29,42,.035+(P-.035)*(42-21)/24.4),(30,28,.035+(P-.035)*(28-21)/24.4),(38,23,0),(17,12,0),(7,-1,0),(22,17,0),(31,94,P),(48,126,P),(56,106,P),(82,93,0),(92,125,0),(89,117,0),(100,66,P),(110,64,P),(139.1,80,P-(P-.035)*(80-67.5)/24.4),(105,77,0),(121,92,0),(36,69,roof+.12),(50,70,roof+.12),(22,137,P+11.43),(151,33,P+7.9248)]:
 person(x,y,z)
for _ in range(28):
 x=rng.uniform(36,61);y=rng.uniform(1,19);person(x,y,0)
for x,y,z in [(39,130.8,P+7.62),(44,130.9,P+7.62),(69,130.8,P+15.24),(80,130.8,P+19.06),(25.7,113,P+11.43),(23,82,P+7.62),(153,33,P+7.9248)]:person(x,y,z)
# Materials and Blender objects; export identical material-group triangulated set for browser.
mats={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=(*c,1);node.inputs['Roughness'].default_value=.72
 if k.startswith('glass'):node.inputs['Roughness'].default_value=.23;node.inputs['Metallic'].default_value=.25
 if k=='water':node.inputs['Roughness'].default_value=.16;node.inputs['Metallic'].default_value=.25
 if k=='metal':node.inputs['Metallic'].default_value=.6;node.inputs['Roughness'].default_value=.4
 if k in ('brick','bricklight','stone','ivory','pave','pavelight','stair'):
  nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=16;noise.inputs['Detail'].default_value=2.0;noise.inputs['Roughness'].default_value=.55;bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.025;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],node.inputs['Normal'])
 mats[k]=m
export=[]
for k,(v,fs) in gr.items():
 if not v:continue
 m=bpy.data.meshes.new(k);m.from_pydata(v,[],fs);m.update();o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);m.materials.append(mats[k])
 m.calc_loop_triangles()
 coords=array('h')
 for tri in m.loop_triangles:
  for idx in tri.vertices:
   coords.extend(round(a*100) for a in m.vertices[idx].co)
 export.append({'name':k,'color':colors[k],'tri':base64.b64encode(coords.tobytes()).decode()})
with gzip.open(out/'concept-c.bin','wt',compresslevel=9) as fp:json.dump({'groups':export,'datum':P,'bounds':[-19,-107,190,155,33],'junctions':junctions},fp,separators=(',',':'))
print('Generated material groups:',len(gr),'vertices',sum(len(v) for v,fs in gr.values()),'triangles',sum(len(base64.b64decode(k['tri']))//18 for k in export))
# Blender lighting with warm, directional sun, neutral paper-blue horizon.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.77,.85,.96,1);bg.inputs['Strength'].default_value=.55
bpy.ops.object.light_add(type='SUN',location=(-60,-40,100));sun=bpy.context.object;sun.rotation_euler=(math.radians(26),math.radians(-32),math.radians(-48));sun.data.energy=2.8;sun.data.angle=math.radians(5)
scene.render.image_settings.file_format='PNG';scene.render.resolution_x=1456;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX' if 'AgX' in [i.name for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
scene.view_settings.look='None';scene.render.film_transparent=False
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def ortho(name,focus,yaw,elev,scale,xres=1456,yres=1000):
 cam.data.type='ORTHO';cam.data.ortho_scale=scale;t=Vector(focus);cam.location=t+Vector((math.cos(yaw)*math.cos(elev),math.sin(yaw)*math.cos(elev),math.sin(elev)))*350;cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.resolution_x=xres;scene.render.resolution_y=yres;scene.render.filepath=os.path.abspath(out/(name+'.png'));bpy.ops.render.render(write_still=True)
def persp(name,location,focus,lens=35):
 cam.data.type='PERSP';cam.data.lens=lens;cam.location=location;cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.resolution_x=1456;scene.render.resolution_y=1000;scene.render.filepath=os.path.abspath(out/(name+'.png'));bpy.ops.render.render(write_still=True)
# Save once before render. Separate building model with site and original slab.
cam.data.type='ORTHO';cam.data.ortho_scale=300;cam.location=(250,-190,220);cam.rotation_euler=(Vector((83,35,6))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('web/public/source/concept-C-learning-terraces.blend'),compress=True)
# from the same camera direction as the user's marked view, plus site overview, arrival and courtyard
ortho('academic-axon',(85,77,9),-1.08,.55,250)
ortho('whole-campus',(85,24,6),-1.08,.68,357)
persp('arrival-plaza',(12,-7,7.1),(35,50,8.5),29)
persp('public-courtyard',(35,93,5.1),(53,132,14.2),30)
persp('study-courtyard',(131,82,3.5),(112,41,10.5),32)
ortho('junction-hinges',(25,108,11),-1.05,.44,105)
ortho('east-hinge',(148,39,8),-1.10,.52,66)
ortho('academic-elevation',(61,134,16),-math.pi/2,.04,115,1500,850)
ortho('site-top',(85,22,3),-math.pi/2,math.pi/2-.0001,315,1200,1450)
