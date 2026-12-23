import bpy, json, base64, math, os
from mathutils import Vector
from array import array
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
D=json.load(open('geometry.json'))
import sys
variant=sys.argv[sys.argv.index('--')+1]
P=json.load(open('variant_params.json'))[variant]

colors={'white':(.94,.92,.86),'concrete':(.85,.86,.83),'glass':(.15,.28,.32),'glazed':(.29,.44,.46),'frame':(.49,.55,.57),'joint':(.58,.60,.57),'ground':(.67,.69,.64),'grass':(.26,.38,.17),'paving':(.74,.70,.61),'trunk':(.23,.13,.06),'leaf':(.17,.34,.14)}
mats={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.26 if k in ['glass','glazed'] else .7
 if k in ['glass','glazed']:p.inputs['Metallic'].default_value=.32
 mats[k]=m
groups={k:[[],[]] for k in colors}
def poly(v,faces,key):
 g=groups[key]; idx=len(g[0]); g[0].extend(v);g[1].extend([tuple(idx+j for j in f) for f in faces])
def box(x,y,z,w,depth,h,dx,dy,nx,ny,key):
 if min(w,depth,h)<=0:return
 v=[(x+u*w/2*dx+s*depth/2*nx,y+u*w/2*dy+s*depth/2*ny,z+zz*h/2) for zz in [-1,1] for u,s in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 poly(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],key)
def tree(x,y,h):
 box(x,y,h*.32,.24,.24,h*.64,1,0,0,1,'trunk')
 # low-poly organically-shaped crown
 import random
 rng=random.Random(int(x*11+y*31));v=[(x,y,h*.43),(x,y,h)]
 for k,(z,r) in enumerate([(h*.62,h*.3),(h*.80,h*.27)]):
  for j in range(12):
   a=math.pi*j/6+(k*.15);rx=r*(.85+.3*rng.random());v.append((x+math.cos(a)*rx,y+math.sin(a)*rx,z+.45*(rng.random()-.5)))
 faces=[]
 for j in range(12):
  k=(j+1)%12;faces.extend([(0,2+k,2+j),(2+j,2+k,14+k,14+j),(1,14+j,14+k)])
 poly(v,faces,'leaf')
source=array('h');source.frombytes(base64.b64decode(D['proposal']))
verts=[tuple(v/100 for v in source[i:i+3]) for i in range(0,len(source),3)]
poly(verts,[tuple(range(i,i+3)) for i in range(0,len(verts),3)],'concrete')
box(87,77,-.62,203,181,1,1,0,0,1,'ground')
box(62,112,-.04,61,34,.12,1,0,0,1,'grass');box(109,63,-.04,45,40,.12,1,0,0,1,'grass');box(95,93,-.02,108,4,.12,1,0,0,1,'paving')
for x,y in [(42,116),(82,118),(43,104),(75,102),(100,76),(123,72),(111,52),(134,54),(9,50),(180,65),(180,90),(130,144),(4,72)]:tree(x,y,6.5)
for b in D['bays']:
 x,y,dx,dy,nx,ny,w,z0,z1,typ,lvl=b;H=z1-z0
 def add(u,dep,z,width,depth,height,color):box(x+u*dx+dep*nx,y+u*dy+dep*ny,z,width,depth,height,dx,dy,nx,ny,color)
 shallow=typ in (1,2,5)
 if variant=='B2' and 49<x<85 and ny<-.90 and abs(y-132.94)<.5 and lvl<4:typ=2
 if typ==3:add(0,-.12,(z0+z1)/2,w,.34,H,'white');continue
 if typ==0:
  add(0,-.40,z1-.32,w,.38,.54,'white')
  op=(abs(x-62)<2.5 and 55<y<100) or (abs(x-109)<2.5 and 95<y<125)
  if not op:add(0,-.54,(z0+z1-.62)/2,w-.14,.14,H-.72,'glazed')
  add(-w/2+.18,-.12,(z0+z1)/2,.35,.56,H,'white')
  if not op:add(0,-.44,(z0+z1-.72)/2,.055,.12,H-.72,'frame')
  continue
 if typ==2:
  add(0,-.38,(z0+z1)/2,w-.06,.12,H-.05,'glazed')
  add(-w/2+.08,-.17,(z0+z1)/2,.15,.30,H,'white')
  add(0,-.19,(z0+z1)/2,.07,.19,H,'frame')
  add(0,-.12,z1-.12,w,.28,.24,'white')
  add(0,.16,z1-.16,w,(1.12 if variant=='B1' else .78),.17,'white')
  continue
 sill=.52 if shallow else .92;head=.42 if shallow else .49
 if typ==5:sill=.48;head=.32
 recess=P['recess'];fin=P['finCourt'] if shallow else P['finOuter']
 add(0,-.06,z0+sill/2,w-.025,.30,sill,'white')
 add(0,-.06,z1-head/2,w-.025,.30,head,'white')
 add(0,-recess,(z0+sill+z1-head)/2,w-.10,.10,H-sill-head,'glazed' if shallow else 'glass')
 add(-w/2+.14,-.05,(z0+z1)/2,.30,.44,H,'white')
 add(0,-recess+.07,(z0+sill+z1-head)/2,.055,.13,H-sill-head,'frame')
 add(0,-recess+.07,z0+sill+(H-sill-head)*.64,w-.19,.12,.055,'frame')
 add(-w/2+.16,fin/2-.12,(z0+sill+z1-head)/2,.19,fin,H-sill-head,'white')
 add(0,.25,z1-.20,w-.025,P['shadeCourt'] if shallow else P['shadeOuter'],.19,'white')
 add(w*.16,.102,z0+sill/2,.020,.018,sill-.025,'joint')
 add(w*.16,.102,z1-head/2,.020,.018,head-.025,'joint')
left,right=(48.6,85.2) if variant=='B2' else (57.64,77.65)
for x in [left,right]:
 box(x,132.48,7.62,P['portalFrame'],P['portalDepth'],15.24,1,0,0,1,'white')
box((left+right)/2,132.48,15.0,right-left+P['portalFrame'],P['portalDepth'],.90,1,0,0,1,'white')
if variant=='B3':
 # Oversailing portal canopy with slender supports; proposed outside slab, subject to clearance check.
 box(67.645,128.1,4.38,24.0,9.0,.42,1,0,0,1,'white')
 for x in [56.1,79.2]:
  box(x,124.1,2.08,.60,.62,4.16,1,0,0,1,'white')
 # Tall white fins mark the courtyard threshold rather than inventing a new occupied volume.
 for x in [55.9,79.4]: 
  box(x,130.9,7.55,.72,3.6,15.10,1,0,0,1,'white')

for name,(v,f) in groups.items():
 if not v:continue
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mats[name])
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.76,.83,.93,1);bg.inputs['Strength'].default_value=.48
bpy.ops.object.light_add(type='SUN',location=(-50,-40,100));sun=bpy.context.object;sun.rotation_euler=(math.radians(25),math.radians(-32),math.radians(-48));sun.data.energy=2.3;sun.data.angle=math.radians(7)

sh=scene.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.6;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=.65;sh.curvature_valley_factor=.9;sh.show_specular_highlight=True;sh.background_type='WORLD';scene.world.color=(.80,.84,.88)
scene.display.render_aa='16'
scene.render.resolution_x=1248;scene.render.resolution_y=832;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='Standard'
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
def render(name,focus,yaw,elev,scale):
 t=Vector(focus);cam.location=t+Vector((math.cos(yaw)*math.cos(elev),math.sin(yaw)*math.cos(elev),math.sin(elev)))*350;cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;scene.render.filepath=os.path.abspath(name);bpy.ops.render.render(write_still=True)

# Matching campus and courtyard viewpoints for comparative review.
render('web/public/assets/variants/'+variant+'-campus.png',(88,77,8),-1.08,.52,260)
cam.data.type='PERSP';cam.data.lens=31
cam.location=(47,99,2.1);cam.rotation_euler=(Vector((68,137,12))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=os.path.abspath('web/public/assets/variants/'+variant+'-court.png');bpy.ops.render.render(write_still=True)
# Editable geometry is preserved in a Blender scene.
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('variant-'+variant+'.blend'),compress=True)
