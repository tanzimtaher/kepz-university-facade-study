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
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['D21','P1']
variant,plaza=opts[:2]
name=variant if plaza=='P1' else plaza
out=Path('web/public/assets/next-study')/name;out.mkdir(parents=True,exist_ok=True)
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
if plaza=='P1':
 # P1 — The Rising Forum. A linear sequence of broad public terraces, water and
 # social seating. Composition is derived from the actual D2 entry-facing wing,
 # not a replica of any of the user-supplied precedents.
 # Grade datum is 0.00 and the upper plaza is exactly 1.2192 m (+4 ft).
 colors.update({'forumstone':(.76,.69,.56),'forumlight':(.90,.83,.69),'forumdark':(.41,.42,.35),
                'waterdeep':(.075,.30,.33),'waterfall':(.20,.53,.54),'wateredge':(.36,.38,.34),
                'seatwood':(.46,.24,.115),'plazabrick':(.62,.29,.155),'hedge':(.26,.40,.21),
                'steel':(.32,.36,.35),'paveline':(.60,.57,.47),'accentstone':(.60,.50,.37)})
 # Four quarter-rise terraces. Ramp runs 6.096 m between 1.8 m landings.
 R=P/4;run=R*20;landing=1.8;ramp_start=15.2
 ends=[ramp_start+(i+1)*run+i*landing for i in range(4)]
 starts=[ramp_start+i*(run+landing) for i in range(4)]
 # paired stairs finish each quarter-rise at matching landings
 levels=[0,R,2*R,3*R,P];ends0=[-8]+ends+[59.42]
 # Fixed entry-site boundary from prior CAD overlay; no alterations to surrounding courtyard or sports precinct.
 rect(-8,-8,63.0,59.42,-.025,0,'forumstone')
 rect(-8,-8,63.0,15.2,-.018,.002,'forumlight')
 # Ground arrival walk and free civic event surface. Paving lines echo framed facade axes.
 rect(18,-8,52,15.2,-.014,.004,'forumlight')
 for x in [18.2,21.3,48.7,51.8]:
  rect(x,-7.7,x+.13,15.17,.006,.024,'forumdark')
 for y in [-4.6,1.8,8.2,14.6]:
  rect(18.5,y,51.7,y+.12,.007,.018,'paveline')
 # Five broad successive plane levels. Left-side zones and right-side landscapes,
 # central 26m clear grand stair, plus separately sloped promenade.
 # A single 35m-wide upper landing merges with the entry canopy and building.
 for i in range(5):
  z=levels[i];y0=ends0[i];y1=ends0[i+1]
  # Each interval before next riser has solid paved terrace.
  if i<4: stairbegin=ends[i]-1.2
  else: stairbegin=y1
  # primary axis: wide rectangular planes; staggered lateral planes
  rect(21, y0, 49, stairbegin,-.018,z+.005,'forumlight')
  # Side terraces rise at main stair group (planters, water on the left).
  if i<4:
   rect(-7.2,y0,21,ends[i],-.019,z+.005,'forumstone')
   rect(49,y0,52.5,ends[i],-.02,z+.005,'forumstone')
  else:
   rect(-7.2,y0,52.5,y1,-.019,z+.005,'forumlight')
  # Four broad pairs of 152.4mm steps, with long level ceremonial landings between.
  if i<4:
   for j in range(2):
    yy=stairbegin+j*.60;zz=z+(j+1)*P/8
    rect(21,yy,49,yy+.60,-.018,zz,'forumstone')
    # Thin high contrast nosings demonstrate step boundaries, subject to detailing.
    rect(21.0,yy+.025,49.0,yy+.10,zz+.004,zz+.020,'forumdark')
   # The lateral garden faces become monolithic seated steps (not a walking stair).
   rect(17.6,stairbegin,20.85,ends[i],-.02,z+R,'accentstone')
   rect(49.15,stairbegin,52.1,ends[i],-.02,z+R,'accentstone')
  # Paving inlay follows raised planes, including off-axis edges.
  if stairbegin-y0>1:
   for x in [22.2,47.8]:
    rect(x,y0+.04,x+.09,stairbegin-.04,z+.008,z+.026,'paveline')
 # Right-hand accessible dry promenade, four 6.096m flights with level landings.
 # Modeled as a nominal 1:20 slope; exact compliance and tactile edge/handrail details need review.
 rect(53,8,60.4,ramp_start,-.02,.004,'forumlight')
 for i,(a,b) in enumerate(zip(starts,ends)):
  z0=levels[i];z1=levels[i+1]
  slope(53,a,60.4,b,z0,z1,'forumlight','y')
  if i<3:rect(53,b,60.4,starts[i+1],-.018,z1,'forumlight')
  # rails follow each continuous ramp flight and intermediate landing; keep a dry lateral path.
  rail((53.12,a),(53.12,b),z0,z1,'steel',2.0,.92)
  rail((60.28,a),(60.28,b),z0,z1,'steel',2.0,.92)
  if i<3:
   for x in [53.12,60.28]:rail((x,b),(x,starts[i+1]),z1,z1,'steel',1.8,.92)
 rect(53,ends[-1],60.4,59.42,-.02,P,'forumlight')
 # Secondary raised planted strip to the east of the sloping pedestrian promenade.
 for i in range(5):
  y0=ends0[i];y1=ends0[i+1]
  if y1-y0>1:
   rect(60.7,y0,63.0,y1,-.02,levels[i]+.15,'plazabrick')
   garden(60.9,y0+.3,62.8,y1-.3,levels[i]+.15,'grass2')
 # Keep level connection into the facade entrance bay, extending the upper plane rather than adding mass.
 rect(14.07,ends[-1],63.0,59.42,-.015,P,'forumlight')
 # Preserve the dry west edge of the plaza, existing path and alternate arrival.
 rect(-8,-8,-7.3,59.42,-.02,.015,'forumdark')
 # Cascading water is a stepped, asymmetric line of four low basins. Each is bounded,
 # with its own rim at terrace level. Water runs down conceptually through spill slots
 # into a wider reflecting basin at zero; no water crosses the pedestrian route.
 # Basin notation: (x1,x2,y1,y2,terrace level) – one original linear chain, offset at two levels.
 pool_specs=[
  (0.7,16.5,2.0,17.75,0.0),
  (6.9,16.5,21.65,28.8,R),
  (6.9,16.5,29.54,36.68,2*R),
  (9.2,16.5,37.44,44.57,3*R),
  (9.2,16.5,45.34,50.6,P),
 ]
 def pool(x1,x2,y1,y2,z):
  # perimeter curb and dark stone interior; shallow reflecting water.
  bottom=z+.025;water=z+.13;rim=z+.29
  rect(x1,y1,x2,y2,z-.015,bottom,'wateredge')
  rect(x1+.30,y1+.30,x2-.30,y2-.30,bottom,water,'waterdeep')
  for a,b,c,d in [(x1,y1,x1+.30,y2),(x2-.30,y1,x2,y2),(x1+.30,y1,x2-.30,y1+.30),(x1+.30,y2-.30,x2-.30,y2)]:
   rect(a,b,c,d,bottom,rim,'wateredge')
  # slim buff stone edge rather than bright industrial tile.
  for a,b,c,d in [(x1-.05,y1,x1+.32,y2),(x2-.32,y1,x2+.05,y2),(x1+.32,y1-.04,x2-.32,y1+.32),(x1+.32,y2-.32,x2-.32,y2+.04)]:
   rect(a,b,c,d,rim-.025,rim+.01,'accentstone')
 for x1,x2,y1,y2,z in pool_specs:pool(x1,x2,y1,y2,z)
 # Four quiet spillways make the stepped grade legible as a water line. Dry side paths stay separate.
 for i in range(1,len(pool_specs)):
  low=pool_specs[i-1];hi=pool_specs[i];xx1,xx2=11.4,14.8
  # original geometry of the terraces extends between the separate basins.
  # A shallow channel connects through the retaining face; conceptual visible flowing sheet.
  ylo=low[3];yhi=hi[2];zlo=low[4]+.13;zhi=hi[4]+.13
  rect(xx1-.18,ylo,xx2+.18,yhi,zlo-.10,zlo,'wateredge')
  rect(xx1,ylo,xx2,yhi,zlo,zlo+.035,'waterfall')
  rect(xx1,yhi-.035,xx2,yhi+.035,zlo,zhi,'waterfall')
 # Upper reflecting pool terminates in a slender stone wall at +4' landing, flanked by student seating.
 rect(9.2,50.6,16.5,51.03,P,P+.55,'plazabrick')
 # Landscape rooms alongside water. Clear dry walk between water and central stair x17..21.
 # Stagger the planting edge and use L-shaped seat walls rather than isolated furniture copies.
 def seatwall(x1,y1,x2,y2,z,k='plazabrick'):
  rect(x1,y1,x2,y2,z,z+.40,k)
  rect(x1-.035,y1-.035,x2+.035,y2+.035,z+.40,z+.47,'seatwood')
 def seat_L(x1,y1,x2,y2,z,side='left'):
  seatwall(x1,y1,x2,y1+.62,z)
  if side=='left':seatwall(x1,y1+.62,x1+.62,y2,z)
  else:seatwall(x2-.62,y1+.62,x2,y2,z)
 # Ground arrival forecourt: informal gathering and shade on both sides, not in direct procession.
 garden(-7.0,-6.5,0.0,15.5,0,'grass2')
 garden(52.1,-6.5,62.5,6.9,0,'grass2')
 for x,y,z,h,r in [(-3.5,-2,0,6.5,3.1),(-3.4,8,0,6.2,2.8),(56.7,0,0,6.5,3.1),(60,4.5,0,5.8,2.4)]:
  tree(x,y,z,h,r)
 seat_L(1.0,-4.7,13.8,-1.0,0,'left')
 seat_L(49.2,-4.7,52.1,1.8,0,'right')
 # Distinct water-side terraces: groves and conversational L-shaped stone seating.
 for i,((x1,x2,y1,y2,z),side) in enumerate(zip(pool_specs,['left','left','left','left','left'])):
  if i==0:
   # near lower water edge a landscape island and long seat on the dry promenade
   seatwall(17.05,5.5,17.75,13.0,0)
   continue
  # Planter garden to west of basins, surfaces keep pedestrians away from spill edge.
  garden(-6.6,y1+.2,4.9,y2-.23,z,'grass2')
  # Rectangular planted islands align to the water. The shaded seminar pavilion
  # occupies the middle terrace, so no tree/planter overlaps its roof or clear floor.
  if i!=2:
   planter(-3.5,y1+.80,3.0,y2-.8,z,.37,'plazabrick')
   tree(.15,(y1+y2)/2,z+.37,5.7,2.6)
   for xx,yy in [(-2.6,y1+1.6),(1.8,y2-1.3)]:
    crown(xx,yy,z+.95,1.0,.72,'leaf2')
  else:
   rect(-5.6,y1+.7,4.3,y2-.35,z,z+.03,'forumlight')
  seat_L(3.4,y1+.55,6.15,y1+3.2,z,'right')
  seatwall(17.2,y1+.5,17.85,y2-.6,z)
 # Dry social platforms along stair, broad seating plinths and small planters offset between step pairs.
 for i in range(4):
  z=levels[i];y0=ends0[i];y1=ends[i]-1.25
  if i==0:y0=9.0
  if y1-y0>2.2:
   seatwall(49.45,y0+.45,50.2,y1-.40,z)
   planter(50.6,y0+.75,52.25,y1-.6,z,.48,'plazabrick')
   for yy in (y0+1.5,y1-1.3):crown(51.45,yy,z+1.08,1.1,.69,'leaf2')
 # Upper forum: generous event terrace merging into entry +4. Frame one civic room with shade.
 garden(-5.8,52.2,7.4,58.8,P,'grass2')
 for x,y in [(-2.2,54.5),(5.0,56.3)]:
  tree(x,y,P,5.9,2.8)
 seat_L(9.5,52.25,15.7,55.3,P,'left')
 seatwall(17.2,52.3,23.5,52.96,P)
 # Shaded seminar/seating pavilion: smaller planar frame aligned with entry canopy, on west terrace.
 # Open sides, solid horizontal rain canopy, planting outside.
 for xx,yy in [(-6.0,29.7),(4.4,29.7),(-6.0,37.0),(4.4,37.0)]:
  rect(xx-.22,yy-.22,xx+.22,yy+.22,2*R,2*R+3.25,'plazabrick')
 rect(-6.6,29.1,5.0,37.6,2*R+3.15,2*R+3.6,'forumdark')
 rect(-6.6,29.1,5.0,29.47,2*R+3.1,2*R+3.62,'plazabrick')
 seatwall(-5.2,30.5,-4.57,35.7,2*R)
 # discreet directional surface bands (not a claimed signage package)
 rect(23.0,47.3,49.3,47.42,P+.007,P+.023,'forumdark')
 rect(23.0,55.9,60.0,56.03,P+.007,P+.023,'forumdark')
 # Scale figures, placed on actual terrace surfaces, not in water/ramp.
 def seated(x,y,z):
  # small student silhouette on the seat, z is seat top
  coat=rng.choice(['person1','person2','person3','person4'])
  box(x,y,z+.33,.35,.25,.61,coat);cyl(x,y,z+.64,z+.88,.115,'skin',8)
  for xx in (x-.1,x+.1):
   box(xx,y-.19,z+.04,.14,.38,.13,'dark');box(xx,y-.35,z-.18,.12,.12,.40,'dark')
 # A few dry activities and a quiet edge. No additional enclosed building programme.
 for x,y,z in [(24,8,0),(33,13,0),(42,9,0),(30,-1,0),(46,4,0),(19,11,0),(21,14,0),(36,23,R),(29,25,R),(44,26,R),
  (33,30,2*R),(25,34,2*R),(43,35,2*R),(28,40,3*R),(37,41,3*R),(46,42,3*R),(27,49,P),(32,51,P),(44,48,P),(50,53,P),(38,57,P),
  (19,24,R),(19,32,2*R),(19,41,3*R),(19,48,P),(2.2,23,R),(3.1,40,3*R),(-1.8,34,2*R)]:
  person(x,y,z)
 for x,y,z in [(4.8,-4.4,.47),(9.0,-4.4,.47),(17.4,8.1,.47),(17.5,24.0,R+.47),(17.5,33.4,2*R+.47),(17.5,40.1,3*R+.47),(17.5,48,P+.47),(49.8,24,R+.47),(49.8,32,2*R+.47),(49.8,40,3*R+.47),(20.8,52.55,P+.47)]:
  seated(x,y,z)
 # Document coordinates for plan and section drawings.
 plaza_data={'datum':P,'levels':levels,'rampStarts':starts,'rampEnds':ends,'poolSpecs':pool_specs,'bounds':[-8,-8,63,59.42],'mainStair':[21,49],'ramp':[53,60.4],'entryCanopy':[27.5,49.2,61.5,59.42]}
 (out/'plaza-layout.json').write_text(json.dumps(plaza_data,indent=2))
 
else:
 # Alternative plazas on the prior approximate CAD registration, same native entry.
 # Both retain a separated 1:20 conceptual route to the +4 ft datum.
 colors.update({'forumstone':(.66,.61,.48),'forumlight':(.84,.77,.61),'forumdark':(.35,.40,.35),'waterdeep':(.058,.23,.26),'waterfall':(.17,.40,.43),'wateredge':(.27,.32,.30),'seatwood':(.43,.25,.13),'plazabrick':(.58,.26,.135),'hedge':(.26,.40,.21),'steel':(.30,.34,.33),'paveline':(.52,.50,.40),'accentstone':(.57,.46,.32)})
 R=P/4;run=R*20;landing=1.8;ramp_start=15.2
 starts=[ramp_start+i*(run+landing) for i in range(4)]
 ends=[a+run for a in starts]
 levels=[0,R,2*R,3*R,P]
 rect(-8,-8,63,59.42,-.025,0,'forumstone')
 rect(53,-8,60.4,ramp_start,-.02,.005,'forumlight')
 for i,(a,b) in enumerate(zip(starts,ends)):
  z=levels[i];z2=levels[i+1]
  slope(53,a,60.4,b,z,z2,'forumlight','y')
  for x in [53.12,60.28]:rail((x,a),(x,b),z,z2,'steel',2,.92)
  if i<3:
   rect(53,b,60.4,starts[i+1],-.018,z2,'forumlight')
   for x in [53.12,60.28]:rail((x,b),(x,starts[i+1]),z2,z2,'steel',1.8,.92)
 rect(53,ends[-1],60.4,59.42,-.02,P,'forumlight')
 # A continuous planted buffer along the ramp edge, with intermittent shrubs.
 for i,(a,b) in enumerate(zip([-8]+ends,ends+[59.42])):
  z=levels[i]
  planter(60.8,a+.30,63,b-.30,z,.32,'plazabrick')
  if b-a>4:
   for yy in [a+1.6,b-1.6]:crown(61.85,yy,z+.97,1.0,.66,'leaf2')
 def pool(x1,x2,y1,y2,z):
  rect(x1,y1,x2,y2,z-.01,z+.035,'wateredge')
  rect(x1+.24,y1+.24,x2-.24,y2-.24,z+.035,z+.14,'waterdeep')
  for a,b,c,d in [(x1,y1,x1+.24,y2),(x2-.24,y1,x2,y2),(x1+.24,y1,x2-.24,y1+.24),(x1+.24,y2-.24,x2-.24,y2)]:
   rect(a,b,c,d,z+.03,z+.29,'accentstone')
 def seatwall(x1,y1,x2,y2,z,k='plazabrick'):
  rect(x1,y1,x2,y2,z,z+.42,k);rect(x1-.02,y1-.02,x2+.02,y2+.02,z+.42,z+.47,'seatwood')
 def social(x1,y1,x2,y2,z,withtree=True,shade=False):
  # Rectangular landscape room, long edge provides social seating and clear entrance.
  planter(x1,y1,x2,y2,z,.38,'plazabrick')
  seatwall(x1,y1-.75,x2,y1-.05,z)
  if withtree:tree((x1+x2)/2,(y1+y2)/2,z+.38,5.6,min(2.65,(x2-x1)*.59))
  else:
   for xx in [x1+.7,x2-.7]: crown(xx,(y1+y2)/2,z+.98,.85,.67,'leaf2')
 def shelter(x1,y1,x2,y2,z,axis='x'):
  # solid rain canopy, set against planter perimeter, not over stair or ramp
  for x,y in [(x1+.4,y1+.4),(x2-.4,y1+.4),(x1+.4,y2-.4),(x2-.4,y2-.4)]:
   rect(x-.18,y-.18,x+.18,y+.18,z,z+3.35,'plazabrick')
  rect(x1,y1,x2,y2,z+3.25,z+3.62,'forumdark')
  rect(x1,y1,x2,y1+.35,z+3.12,z+3.64,'plazabrick')
  bench((x1+x2)/2,y1+1.4,z,min(6,x2-x1-1.2),'x')
 def seated(x,y,z):
  coat=rng.choice(['person1','person2','person3','person4']);box(x,y,z+.33,.35,.25,.61,coat);cyl(x,y,z+.64,z+.88,.115,'skin',8)
  for xx in (x-.1,x+.1):box(xx,y-.19,z+.04,.14,.38,.13,'dark');box(xx,y-.35,z-.18,.12,.12,.40,'dark')
 # Grade bands and dry stair geometries: P2 offset stairs, P3 two bands of four risers.
 if plaza=='P2':
  breaks=ends
  stair_specs=[(18,44,ends[0]-1.2,ends[0],0,R),(26,52.5,ends[1]-1.2,ends[1],R,2*R),(19,43,ends[2]-1.2,ends[2],2*R,3*R),(27,52.5,ends[3]-1.2,ends[3],3*R,P)]
  # Split each full-width grade transition; middle clear path x27..43 overlaps all stairs.
  for i,(x1,x2,a,b,z,z2) in enumerate(stair_specs):
   prev=-8 if i==0 else breaks[i-1]
   rect(-7.4,prev,52.5,a,-.020,z+.005,'forumlight')
   for xx,xe in [(-7.4,x1),(x2,52.5)]:
    if xe-xx>.01:rect(xx,a,xe,b,-.018,z2,'accentstone')
   for j in range(2):
    yy=a+j*.60;zz=z+(j+1)*(z2-z)/2
    rect(x1,yy,x2,yy+.60,-.018,zz,'forumstone');rect(x1,yy+.03,x2,yy+.09,zz+.004,zz+.022,'forumdark')
  rect(-7.4,breaks[-1],52.5,59.42,-.02,P,'forumlight')
  # Alternating water planes. Each basin on its own level; broad transverse lower pool, then narrower insets.
  pools=[(-.4,19.8,1.2,8.1,0),(4.0,16.8,10.1,18.7,0),(-4.8,13.6,22.0,27.2,R),(12.6,25.0,30.0,35.1,2*R),(-3.7,13.8,38.4,43.0,3*R),(6.0,23.0,47.0,51.6,P)]
  for sp in pools:pool(*sp)
  # Substantial planted 'rooms' interlock perpendicular to water plane; shade staggered left/right.
  gardens=[(-6.8,-5.4,.1,1,0),(43,-5,51,11,0),(-6.6,10.1,2.3,17.8,0),(17,22.5,25,27.3,R),(-5.6,30,7,35.9,2*R),(44.4,30.0,51.8,35.7,2*R),(17.3,38.5,25.5,43.0,3*R),(-6.7,47.1,3.8,56.3,P),(10,53.5,25.0,57.7,P)]
  for g in gardens:social(*g,withtree=True)
  # Two sheltered gathering bays on dry platforms. No obstruction across the common stair overlap.
  shelters=[(43.7,23.0,52.1,27.8,R),(-5.8,38.3,3.6,43.1,3*R)]
  # second shelter would overlap west pool; locate on dry west edge in lower forecourt instead.
  shelters=[(43.7,23.0,52.1,27.8,R),(1.5,-5.3,13.4,.4,0)]
  for s in shelters:shelter(*s)
  # Bands that continue the facade's long horizontal lines into the landscape.
  for x1,x2,y,z in [(20,42,5.9,0),(17,42,25.5,R),(26,49,33.6,2*R),(26,52,40.1,3*R),(26,52.1,52.3,P)]:
   rect(x1,y,x2,y+.14,z+.008,z+.023,'paveline')
  # figures stay in clear dry paths; social terrace seats, moving students.
  for x,y,z in [(25,-2,0),(35,5,0),(39,13,0),(26,17,0),(31,24,R),(37,26,R),(30,33,2*R),(39,32,2*R),(45,29.3,2*R),(30,41,3*R),(39,42,3*R),(29,49,P),(38,54,P),(48,52,P),(48,24,R),(9,-2,0)]:person(x,y,z)
  for x,y,z in [(47,-5.39,.47),(21,22.1,R+.47),(48,29.64,2*R+.47),(21,38.1,3*R+.47),(17.5,53.1,P+.47)]:seated(x,y,z)
 else:
  # P3: two broad four-riser flights between a lower event forum, intermediate landing and upper entrance.
  stair_specs=[(17,49,20.3,23.5,0,2*R),(17,49,36.4,39.6,2*R,P)]
  breaks=[23.5,39.6]
  zones=[(-8,20.3,0),(23.5,36.4,2*R),(39.6,59.42,P)]
  for a,b,z in zones: rect(-7.4,a,52.5,b,-.02,z+.005,'forumlight')
  for x1,x2,a,b,z,z2 in stair_specs:
   for j in range(4):
    yy=a+j*.8;zz=z+(j+1)*(z2-z)/4
    rect(x1,yy,x2,yy+.8,-.02,zz,'forumstone')
    rect(x1,yy+.025,x2,yy+.10,zz+.004,zz+.02,'forumdark')
    # West and east side terraces are bleacher seats, not additional step access.
    rect(-7.4,yy,17,yy+.8,-.02,zz,'accentstone')
    rect(49,yy,52.5,yy+.8,-.02,zz,'accentstone')
  # Wide water backdrop on lower arrival, smaller upper linear pond, both beside dry main route.
  pools=[(-5.4,9.7,2.3,17.5,0),(-5.4,11.3,25.2,34.8,2*R),(-5.4,13.7,41.0,51.4,P)]
  for sp in pools:pool(*sp)
  gardens=[(43,-4.8,51.5,15.5,0),(-6.5,-5,8.8,0,0),(12,24.4,16.0,35.4,2*R),(43,24.4,51.5,34.9,2*R),(-6.5,54,12.8,58.5,P),(43,42.2,51.5,49.4,P)]
  for g in gardens:social(*g,withtree=True)
  shelters=[(10.8,3.2,19.0,14.5,0),(18.5,26,29.7,34.5,2*R)]
  for sp in shelters:shelter(*sp)
  # Student theatre seating: two tiers, set in lower and middle terraces, clear stairs to the east.
  # Stage is an open hardscape on the lower terrace, can serve as event platform.
  rect(20,-3.7,41,3.0,.005,.22,'accentstone')
  for i in range(3):
   a=11.1+i*2.0
   seatwall(20.6,a,41.0,a+.86,0)
   for x in [23,28,34,39]:seated(x,a+.43,.47)
  for i in range(2):
   a=29.2+i*2.1
   seatwall(30.4,a,41.8,a+.82,2*R)
   for x in [32,35,39]:seated(x,a+.40,2*R+.47)
  for x,y,z in [(25,-1,.22),(35,-1,.22),(30,5,0),(44,17.8,0),(18,18,0),(46,29,2*R),(31,36,2*R),(43,37.4,2*R+P/8),(28,46,P),(39,49,P),(42,54,P),(19.5,43,P),(15,10,0),(24,29,2*R)]:person(x,y,z)
 # Connect upper terrace to building at actual entry elevation. West perimeter follows previous alignment.
 rect(14.07,51.9,63,59.42,-.02,P,'forumlight')
 rect(-8,-8,-7.4,59.42,-.02,.015,'forumdark')
 plaza_data={'datum':P,'levels':levels,'rampStarts':starts,'rampEnds':ends,'poolSpecs':pools,'bounds':[-8,-8,63,59.42],'stairSpecs':stair_specs,'ramp':[53,60.4],'entryCanopy':[27.5,49.2,61.5,59.42],'gardens':gardens,'shelters':shelters,'plaza':plaza}
 (out/'plaza-layout.json').write_text(json.dumps(plaza_data,indent=2))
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
# Public court: large dry event area on raised terrace, shaded edges on surface.
rect(30.0,95,55.8,121.0,P+.08,P+.105,'pavelight')
for x1,y1,x2,y2 in [(30.6,96.2,34.7,117.8),(50.8,96.1,55.2,117.8)]:
 planter(x1,y1,x2,y2,P+.11,.35,'plazabrick')
 for yy in [y1+3,y2-3]:tree((x1+x2)/2,yy,P+.46,6.0,2.8)
 bench((x1+x2)/2,y1-.6,P,3.7,'x')
for x,y in [(76,103),(90,114),(95,101)]:tree(x,y,0,6.3,3.0)
for x,y,z in [(45,123,P),(70,92,0),(97,109,0),(58,113,P)]:bench(x,y,z,3.8,'y' if x in (97,58) else 'x')
for x,y in [(38,101),(45,110),(41,119),(49,104),(37,113)]:person(x,y,P+.106)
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
# Semi-public court: shaded, smaller orthogonal study pockets on separate datums.
for x1,y1,x2,y2,z in [(100,42,111,49,P),(119,45,131,52,P),(103,81,113,87,0),(123,89,135,96,0)]:
 rect(x1,y1,x2,y2,z+.08,z+.11,'pavelight')
 planter(x1+.2,y1+.2,x1+3.3,y2-.3,z+.12,.33,'plazabrick')
 tree(x1+1.8,(y1+y2)/2,z+.45,5.4,2.5)
 bench(x1+6.2,y1+1.0,z+.11,min(3.8,x2-x1-4),'x');bench(x1+6.2,y2-1.0,z+.11,min(3.8,x2-x1-4),'x')
 person(x1+5.8,(y1+y2)/2,z+.11)
# Keep former open lawns, existing stair and ramp clear.
for x,y,z in [(135,60,P),(99,95,0),(132,79,0)]:tree(x,y,z,5.2,2.4)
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
# Three refinements of D2 on the same slab model.
accent={
'D1':{'frame':(.46,.29,.16),'panel':(.67,.54,.39),'plane':(.86,.75,.57),'fin':(.36,.27,.18),'accent':(.29,.33,.32),'recess':(.15,.22,.24),'roofedge':(.53,.38,.25)},
'D2':{'frame':(.46,.20,.105),'panel':(.65,.30,.16),'plane':(.81,.67,.48),'fin':(.48,.34,.19),'accent':(.25,.31,.34),'recess':(.12,.19,.22),'roofedge':(.58,.30,.16)},
'D21':{'frame':(.30,.18,.12),'panel':(.61,.26,.12),'plane':(.72,.58,.36),'fin':(.40,.30,.19),'accent':(.19,.25,.26),'recess':(.12,.19,.22),'roofedge':(.43,.28,.15)},
'D22':{'frame':(.54,.235,.115),'panel':(.62,.32,.155),'plane':(.79,.68,.49),'fin':(.40,.29,.17),'accent':(.19,.27,.28),'recess':(.12,.19,.22),'roofedge':(.53,.29,.16)},
'D23':{'frame':(.30,.38,.32),'panel':(.58,.30,.18),'plane':(.74,.64,.47),'fin':(.56,.32,.16),'accent':(.21,.29,.29),'recess':(.12,.19,.22),'roofedge':(.37,.44,.36)},
'D3':{'frame':(.29,.40,.36),'panel':(.46,.56,.47),'plane':(.75,.66,.50),'fin':(.42,.51,.40),'accent':(.65,.34,.18),'recess':(.12,.22,.23),'roofedge':(.34,.47,.40)}
}[variant]
colors.update(accent)
colors.update({'glaze':(.18,.32,.35),'glaze2':(.28,.43,.44),'shadow':(.10,.13,.14),'roof':(.87,.82,.71),'roofshade':(.60,.54,.43),'edge':(.66,.61,.51)})
# Original slab mesh remains intact; finish planes are laid in front of source perimeter.
# Individual bays are secondary to the large-scale compositional system.
for b in data['bays']:
 x,y,dx,dy,nx,ny,w,z0,z1,t,lvl=b;z0+=P;z1+=P;H=z1-z0
 axis=x if abs(dx)>.75 else y
 north=y>=130.9 and x>=12.5; west=x<31.5 and y>81.8 and not north
 commons=(59<y<92 and x<94) and not west and not north; low=y<36.2 and x>88; east=x>143 and not low
 inner=t in (1,2,5)
 # Exclude new hinge envelope surfaces from ordinary external window patterns where possible.
 in_hinge=(13.0<x<25 and 132<y<145) or (13.6<x<32 and 74<y<92) or (100<x<111.2 and 132<y<142) or (144<x<150.5 and 101<y<110) or (144.5<x<159.4 and 30<y<36)
 def a(u,d,z,ww,dd,hh,k):box(x+u*dx+d*nx,y+u*dy+d*ny,z,ww,dd,hh,k,dx,dy,nx,ny)
 if in_hinge and t==3:continue
 if t==3:
  a(0,-.22,(z0+z1)/2,w,.32,H-.02,'panel' if variant in ('D21','D22','D23') else 'plane')
  continue
 if lvl==0:
  a(0,-.25,z1-.22,w,.42,.35,'plane')
  # Preserve existing projected undercrofts and junction recesses.
  if not in_hinge and not (inner and int(axis/3.3)%7 in (1,2)):
   a(0,-.85,(z0+z1)/2,w-.22,.12,H-.44,'glaze2')
  a(-w*.44,-.10,(z0+z1)/2,.31,.50,H,'frame')
  continue
 # A tinted glass layer with fewer visible mullions; use shade and solid planes, not small white squares.
 phase=int(math.floor(axis/3.3))
 if variant=='D1':
  sill=.66 if lvl%2 else .40;head=.40
  a(0,-.44,z0+sill/2,w,.35,sill,'accent' if lvl in (2,5) else 'plane')
  a(0,-.50,(z0+sill+z1-head)/2,w-.045,.13,H-sill-head,'glaze2' if inner else 'glaze')
  a(0,-.38,z1-head/2,w,.30,head,'plane')
  a(-w*.48,-.31,(z0+sill+z1-head)/2,.055,.12,H-sill-head,'fin')
  # Thin projected continuous edge rather than outlining every opening.
  if lvl in (1,3,5,7):a(0,.24,z1-.23,w+.01,.87,.24,'frame')
 elif variant in ('D21','D22','D23'):
  # Large solids alternate with long cuts. The position of the recessed openings shifts in bands.
  panel_zone=(north and 29<axis<45 and lvl>=3) or (north and 78<axis<96 and lvl in (1,2)) or (west and 99<axis<113 and lvl>=2) or (low and 115<axis<133 and lvl>=2) or (east and 68<axis<85 and lvl in (1,2))
  sill=1.18 if panel_zone else (.45 if lvl%2 else .70);head=.42
  a(0,-.30,z0+sill/2,w+.01,.46,sill,'panel' if panel_zone else 'plane')
  a(0,-.61,(z0+sill+z1-head)/2,w-.025,.13,H-sill-head,'glaze')
  a(0,-.12,z1-head/2,w+.01,.40,head,'panel' if panel_zone else 'plane')
  a(-w*.48,-.50,(z0+sill+z1-head)/2,.055,.13,H-sill-head,'fin')
  if panel_zone and variant!='D21':a(-w*.32,.14,(z0+sill+z1-head)/2,.22,1.02,H-sill-head,'frame')
  if variant=='D21' and lvl in (2,5,7):a(0,.45,z1-.16,w+.01,1.20,.28,'frame')
  if variant=='D22' and lvl in (2,4,6):a(0,.40,z1-.20,w+.01,.95,.25,'plane')
  if variant=='D23' and (phase//4+lvl//2)%4 in (0,1) and not inner and not in_hinge:
   for j in range(5):a(w*(-.42+j*.21),.42,(z0+sill+z1-head)/2,.125,.75,H-sill-head,'fin')
  if variant=='D23' and lvl in (2,4,6):a(0,.38,z1-.20,w+.01,.75,.27,'frame')
 else:
  sill=.58;head=.40
  a(0,-.27,z0+sill/2,w,.39,sill,'plane')
  a(0,-.61,(z0+sill+z1-head)/2,w-.03,.14,H-sill-head,'glaze2' if inner else 'glaze')
  a(0,-.15,z1-head/2,w,.34,head,'plane')
  a(-w*.48,-.46,(z0+sill+z1-head)/2,.06,.11,H-sill-head,'fin')
  # A screen forms a large porous plane over groups of bays, leaving open picture windows.
  if ((phase//5 + lvl//2) % 3 != 1):
   for j in range(5):a(w*(-.44+j*.22),.38,(z0+sill+z1-head)/2,.12,.76,H-sill-head,'fin')
  if lvl in (2,4,6):a(0,.42,z1-.19,w+.01,.87,.25,'frame')
# Continuous linear and planar compositions around the building faces.
def hbeam(x1,y1,x2,y2,z,w,h,k):
 d=math.hypot(x2-x1,y2-y1)
 if d<.01:return
 dx=(x2-x1)/d;dy=(y2-y1)/d;box((x1+x2)/2,(y1+y2)/2,z,d,w,h,k,dx,dy,-dy,dx)
def edge_frame(x1,y1,x2,y2,zlo,zhi,k,depth=1.2,thick=.95,legs=True,bottom=True):
 d=math.hypot(x2-x1,y2-y1);dx=(x2-x1)/d;dy=(y2-y1)/d
 hbeam(x1,y1,x2,y2,zhi-thick/2,depth,thick,k)
 if bottom:hbeam(x1,y1,x2,y2,zlo+thick/2,depth,thick,k)
 if legs:
  for x,y in [(x1+dx*thick/2,y1+dy*thick/2),(x2-dx*thick/2,y2-dy*thick/2)]:box(x,y,(zlo+zhi)/2,thick,depth,zhi-zlo,k,dx,dy,-dy,dx)
def wrap(points,z,h,w,k):
 for a,b in zip(points,points[1:]):hbeam(*a,*b,z,w,h,k)
def vertical(x,y,z0,z1,w,d,k):rect(x-w/2,y-d/2,x+w/2,y+d/2,z0,z1,k)
# Primary facades: broad strokes at existing floor elevations, selected long wraps.
if variant=='D1':
 # Bronze line turns across the north and west face and closes the corner; one long floating plane.
 for z,hh,ww in [(P+7.62,.74,1.7),(P+19.06,1.10,2.0),(P+30.493,.82,1.5)]:
  wrap([(13.5,144.52),(13.5,132.5),(110.85,132.5),(110.85,154.89)],z,hh,ww,'frame')
 # Flat buff-stone wall ribbons above strips of glass without repetitive outline.
 rect(27,131.6,93,133.0,P+12.0,P+13.05,'plane')
 rect(35,131.5,103,132.9,P+23.1,P+24.15,'plane')
 for z in [P+7.62,P+15.24]:
  wrap([(0,144.52), (24.7,144.52),(24.7,82.69),(14.07,82.69)],z,.66,1.1,'frame')
 for z in [P+3.81,P+11.43]:wrap([(14.07,91.12),(14.07,59.0),(92.66,59.0),(92.66,91.12)],z,.66,1.45,'frame')
 for z in [P+7.9248,P+15.8496]:
  wrap([(91.74,35.5),(159.1,35.5),(159.1,30.93),(174.72,30.93)],z,.70,1.5,'frame')
 for z in [P+7.7756,P+15.5512]:wrap([(145,35.18),(145,109.17),(169.87,109.17)],z,.68,1.35,'frame')
elif variant=='D21':
 # Dominant continuous dark lines cross planes at different heights, returning around corners.
 for pts,z,h,w,k in [
 ([(13.5,145),(13.5,131.7),(68,131.7)],P+11.43,.86,1.9,'frame'),
 ([(40,131.5),(110.85,131.5),(110.85,153.8)],P+22.86,.95,2.1,'frame'),
 ([(13.5,131.8),(96.5,131.8)],P+30.23,.65,1.65,'plane'),
 ([(24.8,84),(24.8,124),(13.5,124)],P+15.24,.80,1.65,'frame'),
 ([(14.07,91.12),(14.07,58.55),(91.8,58.55)],P+7.62,.90,1.9,'frame'),
 ([(91.74,35.85),(158.86,35.85),(158.86,30.93),(173.6,30.93)],P+11.887,.88,1.6,'frame'),
 ([(144.6,35.18),(144.6,108),(169.87,108)],P+7.775,.85,1.55,'frame')]:wrap(pts,z,h,w,k)
 # Finite opaque wall blades are offset to interrupt the long bands, not repeated window outlines.
 for x1,x2,z0,z1 in [(29.8,35.0,P+7.62,P+23.0),(73.4,79.0,P+15.24,P+30.49),(102.0,108.0,P+3.81,P+15.24)]:
  rect(x1,131.1,x2,132.35,z0,z1,'panel')
 for x1,x2,z0,z1 in [(19,26,P,P+11.43),(58,63,P+3.81,P+11.43)]:
  rect(x1,58.5,x2,59.4,z0,z1,'panel')
 rect(23.85,112,25.5,118,P+7.62,P+19.24,'panel')
 rect(128.5,35.1,135,36.75,P+3.96,P+15.85,'panel')
elif variant=='D22':
 # Selectively project frames to form deep galleries; broad non-repeating, asymmetric planes.
 for pts,lo,hi,depth,k,th in [
 ([(13.5,131.45),(46,131.45)],P+3.81,P+19.06,2.9,'frame',1.10),
 ([(45.2,130.82),(80,130.82)],P+19.06,P+30.49,3.3,'plane',1.0),
 ([(81.2,131.2),(110.85,131.2)],P+7.62,P+22.86,2.6,'accent',.95),
 ([(25.25,94),(25.25,128)],P+3.81,P+19.24,2.7,'frame',1.05),
 ([(14.07,58.1),(43.7,58.1)],P,P+11.43,2.9,'frame',1.10),
 ([(44.5,57.9),(91,57.9)],P+3.81,P+11.43,2.7,'plane',.95),
 ([(91.74,36.1),(128,36.1)],P+3.9624,P+15.8496,2.7,'frame',1.0),
 ([(127.6,36.4),(158.86,36.4)],P,P+11.8872,2.7,'accent',1.0),
 ([(143.9,52),(143.9,94)],P+3.89,P+15.55,2.8,'frame',.95)]:
  edge_frame(*pts[0],*pts[1],lo,hi,k,depth,th,True,True)
 # Intersecting broad panels + knife-edge band. The panels are a conceptual envelope, not a verified program.
 for x1,x2,z0,z1 in [(34.1,40.0,P+15.24,P+30.49),(83.8,89.6,P+3.81,P+19.06)]:rect(x1,130.75,x2,132.4,z0,z1,'panel')
 hbeam(13.5,130.9,93,130.9,P+19.06,2.30,.66,'plane')
 hbeam(43,130.6,110.8,130.6,P+30.20,2.4,.62,'frame')
 rect(22.7,57.9,30.1,59.1,P,P+11.43,'panel')
 # Low, roofed courtyard-facing galleries can become sheltered informal learning edges.
 # Existing openings must be coordinated; no additional enclosed floors proposed.
else:
 # Layered selectively porous planes; concentrated screen panels instead of continuous grille.
 for pts,lo,hi,k in [
 ([(14,131.7),(47,131.7)],P+3.81,P+19.06,'frame'),
 ([(47,131.3),(86,131.3)],P+15.24,P+30.49,'plane'),
 ([(86,131.6),(110.8,131.6)],P+3.81,P+15.24,'frame'),
 ([(24.8,93),(24.8,128)],P+3.81,P+19.24,'frame'),
 ([(14.07,58.6),(92.66,58.6)],P+3.81,P+11.43,'frame'),
 ([(92,36.2),(158.5,36.2)],P+3.96,P+15.85,'frame'),
 ([(144.6,41),(144.6,102)],P+3.89,P+15.55,'frame')]:edge_frame(*pts[0],*pts[1],lo,hi,k,1.9,.85,True,True)
 for x1,x2,lo,hi in [(17,29,P+4.0,P+18.8),(52,67,P+16,P+30.10),(94,105,P+4.2,P+14.8)]:
  for i in range(int((x2-x1)/.54)+1):
   x=x1+i*.54;rect(x-.11,130.32,x+.11,131.08,lo,hi,'fin')
  for zz in [lo,hi]:hbeam(x1,130.68,x2,130.68,zz,.85,.30,'frame')
 rect(31,131.1,36.5,132.55,P+19.06,P+30.49,'panel')
 rect(66,131.1,71,132.55,P+3.81,P+15.24,'panel')
# Add a buildable-looking sheltered arrival as a horizontal civic canopy on the +4 ft datum.
roof=P+11.43
k='frame';rect(27.5,49.2,61.5,59.4,P+7.62-.58,P+7.62,k)
rect(28.5,49.6,60.6,59.1,P+7.62-.68,P+7.62-.58,'plane')
rect(27.5,49.2,61.5,49.48,P+7.62-.72,P+7.62+.10,'panel')
rect(27.25,49.25,28.25,59.15,P,P+7.62-.58,'panel')
for x in [28.05,60.8]:rect(x-.35,50.0,x+.35,50.75,P,P+7.62-.58,'frame')
# Rooftop commons terrace, still enclosed by the main rectilinear outline.
rect(36,62,60,86,roof,roof+.12,'pavelight')
for x,y in [(37,66),(58,66),(37,80),(58,80)]:vertical(x,y,roof,roof+3.4,.30,.30,'frame')
for y in [66,80]:hbeam(36.5,y,58.5,y,roof+3.4,.7,.34,'frame')
for x in range(37,59,2):hbeam(x,65.7,x,80.3,roof+3.57,.16,.22,'fin')
rail((36,62),(60,62),roof+.12,roof+.12);rail((60,62),(60,86),roof+.12,roof+.12)
# Complete each original cut-out at the roof level of the host volume; roofs are NOT additional floors.
# Distinct geometry for five marked edge groups. Cover EXACT corner voids; a continuous frame is the external
# geometric envelope, with screened or open internal volume. New terraces are conceptual, not surveyed.
junctions=[
 {'id':'J1','name':'North–west / tower corner','rect':[13.50,132.94,24.28,144.52],'top':30.4927,'div':[11.43,19.2389],'faces':['south','west'],'note':'complete tall north bar outline; lower west roof intersects'},
 {'id':'J2','name':'West–commons / stepped corner','rect':[14.07,74.66,31.50,91.12],'top':11.43,'div':[7.62],'faces':['south','east'],'note':'complete commons rectangle and upper west notch'},
 {'id':'J3','name':'North–connector / tower east edge','rect':[101.0,132.94,106.13,140.87],'top':30.4927,'div':[11.43,22.8695],'faces':['south'],'note':'complete north bar east edge; lower covered connector link'},
 {'id':'J4','name':'Connector–east / elbow','rect':[144.48,101.85,149.72,109.17],'top':15.5512,'div':[7.62],'faces':['west','north'],'note':'complete east bar corner and connector roof'},
 {'id':'J5','name':'South–east / student wing','rect':[145.14,30.93,158.86,35.18],'top':15.8496,'div':[7.9248],'faces':['north','east'],'note':'complete south wing roof outline; align with east bar'}
]
def roofplate(x1,y1,x2,y2,z,k='roof',th=.48):
 rect(x1,y1,x2,y2,z-th,z,k)
def face_axis(x1,y1,x2,y2,side):
 return {'south':(x1,y1,x2,y1),'north':(x1,y2,x2,y2),'west':(x1,y1,x1,y2),'east':(x2,y1,x2,y2)}[side]
def junction(j):
 x1,y1,x2,y2=j['rect'];z=P+j['top'];base=P
 # Roof plate precisely closes the silhouette, top flush with host roof; outer fascia wraps seam.
 roofplate(x1,y1,x2,y2,z+.035,'roof',.43)
 # roof perimeter closed at all four edges, not a freestanding canopy inside the corner.
 wrap([(x1,y1),(x2,y1),(x2,y2),(x1,y2),(x1,y1)],z-.20,.72,1.0,'frame')
 # Preserve visible open void between decks. Deck corners concept-only; no implied enclosed area.
 for q in j['div']:
  zz=P+q
  roofplate(x1+.12,y1+.12,x2-.12,y2-.12,zz,'roofshade',.28)
  for side in j['faces']:
   a,b,c,d=face_axis(x1+.25,y1+.25,x2-.25,y2-.25,side);rail((a,b),(c,d),zz,zz,'metal',2.25)
 # Full-height 3D framework lies on the exterior geometrical plane, not inset in notch.
 for side in j['faces']:
  a,b,c,d=face_axis(x1,y1,x2,y2,side)
  if variant=='D1':
   edge_frame(a,b,c,d,base,z+.14,'frame',1.25,.92,True,False)
   for q in j['div']:hbeam(a,b,c,d,P+q,1.2,.65,'frame')
  elif variant in ('D21','D22'):
   edge_frame(a,b,c,d,base,z+.14,'frame',1.45,1.12,True,False)
   # One tall textured planar cheek is layered on the outer edge; majority stays open.
   L=math.hypot(c-a,d-b)
   if L>4:
    dx=(c-a)/L;dy=(d-b)/L; ww=min(2.0,L*.22)
    box(a+dx*ww/2,b+dy*ww/2,(base+z)/2,ww,.60,z-base,'panel',dx,dy,-dy,dx)
    for q in j['div']:hbeam(a,b,c,d,P+q,1.1,.55,'accent')
  else:
   edge_frame(a,b,c,d,base,z+.14,'frame',1.2,.88,True,False)
   L=math.hypot(c-a,d-b);dx=(c-a)/L;dy=(d-b)/L
   # Large-format porous screen, around ~50% of one plane; clear aerial roof, void behind fins.
   for n in range(1,max(2,int(L/.68))):
    t=n*.68
    if t>L*.68:break
    box(a+dx*t,b+dy*t,(base+z)/2,.14,.34,z-base,'fin',dx,dy,-dy,dx)
   for q in j['div']:hbeam(a,b,c,d,P+q,1.05,.55,'frame')
 # Open spatial connection at ground; deck footprint above unchanged circulation.
 rect(x1,y1,x2,y2,-.012,P-.007,'pavelight')
for j in junctions:junction(j)
if variant=='D22':
 for j in junctions:
  x1,y1,x2,y2=j['rect']
  for q in j['div']:
   zz=P+q
   if x2-x1>=5 and y2-y1>=4:
    bench((x1+x2)/2,y1+.85,zz,min(3.3,x2-x1-1.5),'x')
    person((x1+x2)/2,y1+2.0,zz)
    # modest planting in one corner, not in assumed through route
    planter(x2-1.25,y2-1.35,x2-.35,y2-.35,zz,.32,'plazabrick')
    crown(x2-.80,y2-.85,zz+.85,.72,.48,'leaf2')

# Additional roof closures at the lower roofs of interlock zones: exact missing cuts on adjacent source slabs.
# J1: complete west bar's north-east corner at its own roof datum, beneath the full-height tower frame.
roofplate(13.50,132.98,24.28,144.56,P+19.2389+.02,'roof')
# J2: west bar notch; cap flush to high roof, full-height frame across notch (lower void remains open).
roofplate(14.07,82.73,19.53,91.16,P+19.2389+.02,'roof');edge_frame(14.07,82.73,19.53,82.73,P+11.43,P+19.2389,'frame',1.1,.8,True,False)
edge_frame(19.53,82.73,19.53,91.16,P+11.43,P+19.2389,'frame',1.1,.8,True,False)
# J2 upper commons: fill the south-west interlock recess precisely. Adjacent slab remains.
# J3: cover the real void between upper bar and low connector, at connector roof datum.
roofplate(105.88,121.36,110.85,132.94,P+7.62,'roof')
edge_frame(105.88,121.36,105.88,132.94,P,P+7.62,'frame',.88,.72,True,False)
# J4: complete connector elbow and east roof's missing corner. Lower leg roof preserves open arcade.
roofplate(144.48,101.85,149.72,109.17,P+7.62,'roof')
# The western/southern L in the connector has an overhead plane but retains an open arcade.
roofplate(105.88,101.85,128.71,111.31,P+7.62,'roof')
edge_frame(105.88,101.85,128.71,101.85,P,P+7.62,'frame',1,.7,True,False)
roofplate(145.14,101.85,149.72,109.17,P+15.5512+.02,'roof')
# J5: align the east wing's lower roof notch separately; only 0.30m height difference.
roofplate(145.14,30.93,158.86,35.18,P+15.5512+.018,'roof')
# Roofline outline accents at primary building perimeter: strong continuous lines connect frames.
for pts,level in [
 ([(13.5,154.89),(13.5,132.94),(110.85,132.94),(110.85,154.89),(13.5,154.89)],30.4927),
 ([(0,82.73),(24.28,82.73),(24.28,144.56),(0,144.56),(0,82.73)],19.2389),
 ([(14.07,59.42),(92.66,59.42),(92.66,91.12),(14.07,91.12),(14.07,59.42)],11.43),
 ([(105.88,101.85),(149.72,101.85),(149.72,121.36),(105.88,121.36),(105.88,101.85)],7.62),
 ([(145.14,30.93),(174.72,30.93),(169.87,109.17),(145.14,109.17),(145.14,30.93)],15.5512),
 ([(91.74,35.18),(91.74,0),(158.86,6.57),(158.86,35.18),(91.74,35.18)],15.8496)
 ]:wrap(pts,P+level+.10,.52,.68,'roofedge')
# Student figures in original retained courtyards and main roof terrace.
for x,y,z in [(31,94,P),(48,126,P),(56,106,P),(82,93,0),(92,125,0),(89,117,0),(100,66,P),(110,64,P),(139.1,80,P-(P-.035)*(80-67.5)/24.4),(105,77,0),(121,92,0),(36,69,roof+.12),(50,70,roof+.12)]:person(x,y,z)
# Materials and Blender objects; export identical material-group triangulated set for browser.
mats={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=(*c,1);node.inputs['Roughness'].default_value=.72
 if k.startswith('glass') or k.startswith('glaze'):node.inputs['Roughness'].default_value=.23;node.inputs['Metallic'].default_value=.25
 if k in ('water','waterdeep','waterfall'):node.inputs['Roughness'].default_value=.115;node.inputs['Metallic'].default_value=.28
 if k=='metal':node.inputs['Metallic'].default_value=.6;node.inputs['Roughness'].default_value=.4
 if k in ('brick','bricklight','stone','ivory','pave','pavelight','stair','panel','plane','frame','forumstone','forumlight','plazabrick','accentstone'):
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
with gzip.open(out/'geometry.bin','wt',compresslevel=9) as fp:json.dump({'groups':export,'datum':P,'bounds':[-19,-107,190,155,34],'junctions':junctions},fp,separators=(',',':'))
print('Generated material groups:',len(gr),'vertices',sum(len(v) for v,fs in gr.values()),'triangles',sum(len(base64.b64decode(k['tri']))//18 for k in export))
# Blender lighting with warm, directional sun, neutral paper-blue horizon.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False
scene.render.threads_mode='FIXED';scene.render.threads=9
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.77,.85,.96,1);bg.inputs['Strength'].default_value=.55
bpy.ops.object.light_add(type='SUN',location=(-60,-40,100));sun=bpy.context.object;sun.rotation_euler=(math.radians(26),math.radians(-32),math.radians(-48));sun.data.energy=2.8;sun.data.angle=math.radians(5)
scene.render.image_settings.file_format='PNG';scene.render.resolution_x=1280;scene.render.resolution_y=880;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX' if 'AgX' in [i.name for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
scene.view_settings.look='None';scene.render.film_transparent=False
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def ortho(name,focus,yaw,elev,scale,xres=1280,yres=880):
 cam.data.type='ORTHO';cam.data.ortho_scale=scale;t=Vector(focus);cam.location=t+Vector((math.cos(yaw)*math.cos(elev),math.sin(yaw)*math.cos(elev),math.sin(elev)))*350;cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.resolution_x=xres;scene.render.resolution_y=yres;scene.render.filepath=os.path.abspath(out/(name+'.png'));bpy.ops.render.render(write_still=True)
def persp(name,location,focus,lens=35):
 cam.data.type='PERSP';cam.data.lens=lens;cam.location=location;cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.resolution_x=1280;scene.render.resolution_y=880;scene.render.filepath=os.path.abspath(out/(name+'.png'));bpy.ops.render.render(write_still=True)
# Save once before render. Separate building model with site and original slab.
cam.data.type='ORTHO';cam.data.ortho_scale=300;cam.location=(250,-190,220);cam.rotation_euler=(Vector((83,35,6))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('web/public/source/'+name+'-next-study.blend'),compress=True)


print('Saved model',name)
