import bpy,math,sys,os
from pathlib import Path
from mathutils import Vector
name=sys.argv[sys.argv.index('--')+1]
out=Path('web/public/assets/next-study')/name
scene=bpy.context.scene;cam=scene.camera
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False
scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=1060;scene.render.resolution_y=720;scene.render.resolution_percentage=100
def persp(n,loc,t,lens):
 cam.data.type='PERSP';cam.data.lens=lens;cam.location=loc;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=os.path.abspath(out/(n+'.png'));bpy.ops.render.render(write_still=True)
if name=='P2':
 persp('arrival-eye',(33,-6,1.75),(35,51,8),24)
 persp('water-eye',(3.8,9.2,1.83),(27,39,4.2),25)
 persp('public-eye',(58.0,99.0,2.88),(42,125,8.6),24)
 persp('semi-eye',(115,77,1.85),(129,47,7),25)
 persp('junction-eye',(35,120,2.9),(19,139,11.0),23)
else:
 persp('arrival-eye',(44,-6,1.75),(33,51,7),24)
 persp('forum-eye',(42,10,2.5),(27,30,5),26)
