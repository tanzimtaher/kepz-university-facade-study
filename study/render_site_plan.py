import bpy, json, math, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
D=json.load(open('plan_geometry.json'))
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);return m
m={k:mat(k,c) for k,c in {'site':(.84,.83,.78),'mass':(.94,.93,.88),'roof':(.94,.94,.91),'grass':(.51,.63,.39),'path':(.50,.47,.40),'field':(.25,.40,.23),'line':(.98,.98,.90),'tree':(.26,.43,.19),'trunk':(.27,.19,.12),'wall':(.59,.65,.61),'base':(.76,.79,.77)}.items()}
def xy(p):return ((p[0]-580)/10,(780-p[1])/10)
def prism(name,p,z,h,key):
 coords=[xy(v) for v in p]; n=len(coords);verts=[(x,y,q) for q in [z,z+h] for x,y in coords]; faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(m[key]);return o
prism('site base',D['site'],-1,1,'site')
for i,(name,p,_) in enumerate(D['courts']):prism(name,p,0,.12+i*.003,'grass')
for i,p in enumerate(D['paths']):prism('walkway '+str(i),p,0,.17+i*.006,'path')
for i,(name,p,h) in enumerate(D['blocks']):
 # low-relief height chosen only to separate masses in diagram, not to assert storey count
 prism(name,p,0,h*.47+i*.007,'mass')
for k in ('field','basket'):prism(k,D[k],0,.21,'field')
def tube(a,b,z,width,key='line'):
 a=xy(a);b=xy(b);d=Vector((b[0]-a[0],b[1]-a[1],0));bpy.ops.mesh.primitive_cube_add(size=1,location=((a[0]+b[0])/2,(a[1]+b[1])/2,z));o=bpy.context.object;o.dimensions=(d.length,width,.04);o.rotation_euler[2]=math.atan2(d.y,d.x);o.data.materials.append(m[key])
def outline(p,z=.25,width=.13):
 for a,b in zip(p,p[1:]+p[:1]):tube(a,b,z,width)
outline([(705,1058),(925,1058),(925,1378),(705,1378)])
tube((705,1218),(925,1218),.25,.13)
outline([(767,1058),(863,1058),(863,1118),(767,1118)])
outline([(767,1318),(863,1318),(863,1378),(767,1378)])
outline([(482,1293),(530,1293),(530,1428),(482,1428)])
tube((482,1360),(530,1360),.25,.13)
for x,y,r in [(815,1218,28),(506,1360,11)]:
 p=[(x+math.cos(i*math.tau/48)*r,y+math.sin(i*math.tau/48)*r) for i in range(48)];outline(p,.25,.10)
for x,y,r in D['trees']:
 x,y=xy((x,y));h=r*.09
 bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.15,depth=h,location=(x,y,h/2));bpy.context.object.data.materials.append(m['trunk'])
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r*.068,location=(x,y,h));o=bpy.context.object;o.scale.z=1.1;o.data.materials.append(m['tree'])
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.80,.87,.93,1);bg.inputs['Strength'].default_value=.55
bpy.ops.object.light_add(type='SUN',location=(-60,-40,100));sun=bpy.context.object;sun.rotation_euler=(math.radians(27),math.radians(-31),math.radians(-28));sun.data.energy=2.25;sun.data.angle=math.radians(8)
bpy.ops.object.camera_add(location=(90,-100,130));c=bpy.context.object;c.rotation_euler=(Vector((0,0,0))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=163;scene.camera=c
scene.render.resolution_x=1280;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='Standard';scene.render.filepath=os.path.abspath('web/public/assets/site-plan-3d.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('site-plan-interpretation.blend'),compress=True)
