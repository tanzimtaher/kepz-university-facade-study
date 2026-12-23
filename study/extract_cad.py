exec(open('inspect_skp.py').read().split('print_tree(0')[0])
import numpy as np,json
def dd(p,n): return {t:(q,s) for t,q,s in children(p,p+n)}
def raw(pair):p,n=pair;return b[p:p+n]
def sub(pair):return dd(*pair)
def kids(pair):p,n=pair;return children(p,p+n)
def key(pair):return int.from_bytes(raw(pair),'little')
def entity(d):return key(sub(sub(d[0x7d0])[0x5dc])[0x5de])
defs={}
for t,p,n in children(0x3f35,0x3f35+7333756):
 d=dd(p,n)
 if 0x1388 in d:
  e=sub(d[0x1388])
  defs[entity(e)]=(raw(d[0x157e]).decode(errors='replace'),e)
origin=np.array([42295.7,14216.23,0])
faces=[]; all_edges=[]; instances=[]; errors=collections.Counter()
def walk(e,mat,off,name,level=0):
 verts={}; edges={}
 for t,p,n in kids(e[0x1389]) if 0x1389 in e else []:
  d=dd(p,n)
  try: verts[key(sub(d[0x5dc])[0x5de])]=np.array(struct.unpack('<3d',raw(d[0x9c5])))
  except:errors['vertex']+=1
 for t,p,n in kids(e[0x138a]) if 0x138a in e else []:
  d=dd(p,n)
  try: edges[entity(d)]=(key(d[0xbb9]),key(d[0xbba]))
  except:errors['edge']+=1
 if 'thesis lvl' in name:
  for a1,a2 in edges.values():
   if a1 in verts and a2 in verts:
    all_edges.append([((mat@verts[v]+off-origin)*.0254).round(4).tolist() for v in [a1,a2]])
 start=len(faces)
 for t,p,n in kids(e[0x138b]) if 0x138b in e else []:
  d=dd(p,n); loops=[]
  try:
   for a,q,s in kids(d[0xdae]):
    for a2,q2,s2 in children(q,q+s):
     loop=[]; ends=[]
     for a3,q3,s3 in children(q2,q2+s2):
      ed=dd(q3,s3); v1,v2=edges[key(ed[0xfa1])]
      if key(ed[0xfa2]):v1,v2=v2,v1
      loop.append(v1);ends.append(v2)
     if len(loop)>2:
      if any(ends[i]!=loop[(i+1)%len(loop)] for i in range(len(loop))):errors['loop discontinuity']+=1
      loops.append([((mat@verts[v]+off-origin)*0.0254).round(4).tolist() for v in loop])
   if loops:faces.append({'g':name,'loops':loops})
  except Exception as ex:errors['face '+str(ex)[:40]]+=1
 if level<=1 and len(faces)>start:
  coords=np.array([v for f in faces[start:] for l in f['loops'] for v in l])
  print(' '*level,name, 'faces',len(faces)-start,'min',coords.min(axis=0).round(2),'max',coords.max(axis=0).round(2))
 for tag in (0x138c,0x138d):
  for t,p,n in kids(e[tag]) if tag in e else []:
   d=dd(p,n)
   if t==0x1d4c:d=sub(d[0x1964])
   if 0x1967 not in d:errors['instance']+=1;continue
   ident=key(d[0x1967])
   if ident not in defs:errors['missing def']+=1;continue
   vals=struct.unpack('<13d',raw(d[0x1966]))
   m=np.array(vals[:9]).reshape(3,3).T; o=np.array(vals[9:12])
   label,ee=defs[ident]
   if level<10:walk(ee,mat@m,mat@o+off,name+'/'+label+f'@{entity(d)}',level+1)
walk(dd(0x7026bd,8507),np.eye(3),np.zeros(3),'Root')
print('faces',len(faces),'errors',errors)
json.dump(all_edges,open('embedded_cad_edges.json','w'),separators=(',',':'))
