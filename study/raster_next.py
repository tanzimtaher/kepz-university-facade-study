import json,gzip,base64,struct,sys,os,subprocess
from pathlib import Path
from PIL import Image
name=sys.argv[1]; folder=Path('web/public/assets/next-study')/name
groups=json.load(gzip.open(folder/'geometry.bin','rt'))['groups']
tri=bytearray()
for g in groups:
 raw=base64.b64decode(g['tri']);c=g['color']
 for vs in struct.iter_unpack('<9h',raw):tri+=struct.pack('<12f',*(v/100 for v in vs),*c)
tmp='/tmp/next-'+name+'.bin';open(tmp,'wb').write(struct.pack('<I',len(tri)//48)+tri)
subprocess.run(['/tmp/render_next',tmp,str(folder),'recommend' if name=='P2' else ('plaza' if name=='P3' else 'facade')],check=True)
for f in folder.glob('*.ppm'):
 im=Image.open(f);im.save(f.with_suffix('.webp'),quality=88,method=4);f.unlink()
