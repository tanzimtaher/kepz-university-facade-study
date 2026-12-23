(async () => {
const root=document.getElementById('kepz-3d'),canvas=root.querySelector('canvas'),note=root.querySelector('#kepz-note');
const load=async url=>{const r=await fetch(url);if(!r.ok)throw new Error('Model data could not be loaded');return JSON.parse(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).text())};
const data=await load('/assets/geometry.bin');const meshPaths={6:'/assets/concept-c/concept-c.bin',7:'/assets/compositions/D1/geometry.bin',8:'/assets/compositions/D2/geometry.bin',9:'/assets/compositions/D3/geometry.bin',10:'/assets/rising-forum/geometry.bin',11:'/assets/next-study/D21/geometry.bin',12:'/assets/next-study/D22/geometry.bin',13:'/assets/next-study/D23/geometry.bin',14:'/assets/next-study/P2/geometry.bin',15:'/assets/next-study/P3/geometry.bin'};const meshCache=new Map();
const gl=canvas.getContext('webgl2',{antialias:true,alpha:false,preserveDrawingBuffer:true});
const ctx=gl?null:canvas.getContext('2d',{alpha:false});
if(!gl&&!ctx)throw new Error('No graphics context available');
let mesh=null,buf=null,loc={};
if(ctx)root.querySelector('.live-label').innerHTML='<i></i> Compatibility mode';
const vert=`#version 300 es
precision highp float;
in vec3 pos;in vec3 col;
uniform vec3 rightV, upV, camV,target;
uniform vec2 scale;
out vec3 world;out vec3 tint;
void main(){vec3 d=pos-target;world=pos;tint=col;gl_Position=vec4(dot(d,rightV)/scale.x,dot(d,upV)/scale.y,-dot(d,camV)/400.,1.);}`;
const frag=`#version 300 es
precision highp float;
in vec3 world;in vec3 tint;uniform float clipY;out vec4 outColor;
void main(){if(world.y<clipY)discard;vec3 n=normalize(cross(dFdx(world),dFdy(world)));vec3 light=normalize(vec3(-0.65,-0.5,0.95));float lum=.64+.36*max(dot(n,light),0.);float ao=.94+.06*clamp(world.z/12.,0.,1.);outColor=vec4(tint*lum*ao,1.);}`;
function shader(kind,source){const s=gl.createShader(kind);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;}
if(gl){
const program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,vert));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,frag));gl.linkProgram(program);gl.useProgram(program);
['rightV','upV','camV','target','scale','clipY'].forEach(k=>loc[k]=gl.getUniformLocation(program,k));
buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);const p=gl.getAttribLocation(program,'pos'),c=gl.getAttribLocation(program,'col');gl.enableVertexAttribArray(p);gl.enableVertexAttribArray(c);gl.vertexAttribPointer(p,3,gl.FLOAT,false,24,0);gl.vertexAttribPointer(c,3,gl.FLOAT,false,24,12);
gl.enable(gl.DEPTH_TEST);
}
const decode=v=>new Int16Array(Uint8Array.from(atob(v),c=>c.charCodeAt(0)).buffer);const original=decode(data.base),proposal=decode(data.proposal);
const ground=[.81,.82,.79],concrete=[.95,.95,.93],white=[.985,.979,.951],spandrel=[.94,.94,.91],glass=[.30,.45,.48],glazed=[.42,.57,.58],joint=[.74,.76,.75],frame=[.69,.74,.75],lawn=[.64,.72,.56],paving=[.84,.82,.76],shade=[.87,.88,.84];
let xyz=[],count=0;
const faceIds=[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]];
function tri(a,b,c,clr){xyz.push(...a,...clr,...b,...clr,...c,...clr);}
function box(x,y,z,w,depth,h,dx,dy,nx,ny,clr){
 if(w<=0||h<=0||depth<=0)return;
 const v=[];for(const zz of [-1,1])for(const [u,vv] of [[-1,-1],[1,-1],[1,1],[-1,1]])v.push([x+u*w/2*dx+vv*depth/2*nx,y+u*w/2*dy+vv*depth/2*ny,z+zz*h/2]);
 for(const [a,b,c,d] of faceIds){tri(v[a],v[b],v[c],clr);tri(v[a],v[c],v[d],clr);}
}
function tree(x,y,height=5.5){
 box(x,y,height*.31,.22,.22,height*.62,1,0,0,1,[.39,.33,.23]);
 const pts=[],r=height*.35,z=height*.72,clr=[.27,.46,.30];for(let i=0;i<10;i++){let a=i*Math.PI/5;pts.push([x+Math.cos(a)*r,y+Math.sin(a)*r,z]);}
 for(let i=0;i<10;i++){tri([x,y,z+height*.32],pts[i],pts[(i+1)%10],clr);tri([x,y,z-height*.27],pts[(i+1)%10],pts[i],clr);}
}
let clipY=-10000;const params=new URLSearchParams(location.search);const requested=Number(params.get("mode"));let mode=params.has("mode")&&Number.isInteger(requested)&&requested>=0&&requested<=15?requested:14,yaw=-1.08,elev=.42,zoom=1,target=[87,77,10];
const labels=['Original source model · native slab and structural faces','A · regular white grid and window fins','B · deeper shade fins and recessed glazing','B1 · stronger shade and deeper recess','B2 · wide framed glazed portal','B3 · sheltered sculptural arrival','C · Learning terraces · three covered junctions and +4 ft campus datum','D1 · Linear ribbons · five continuous geometric envelopes','D2 · Interlocking planes · five continuous geometric envelopes','D3 · Porous screens · five continuous geometric envelopes','P1 · Rising Forum · D2 massing and stepped water plaza','D2.1 · Intersecting planes','D2.2 · Inhabited frames','D2.3 · Layered planes','P2 · Interlocking landscape · D2.2 campus','P3 · Academic amphitheatre · D2.2 campus'];
function selectedColor(c,n){return n>=7?Math.pow(c,1/2.2):c;}
async function getMesh(n){
 if(!meshCache.has(n)){const promise=load(meshPaths[n]).then(concept=>{let total=0;const groups=concept.groups.map(g=>{const a=decode(g.tri);total+=a.length*2;return [a,g.color]});const result=new Float32Array(total);let j=0;for(const [a,c] of groups)for(let i=0;i<a.length;i+=3){result[j++]=a[i]/100;result[j++]=a[i+1]/100;result[j++]=a[i+2]/100;result[j++]=selectedColor(c[0],n);result[j++]=selectedColor(c[1],n);result[j++]=selectedColor(c[2],n);}return result;});meshCache.set(n,promise);promise.catch(()=>meshCache.delete(n));}
 return meshCache.get(n);
}
async function build(){
 if(mode>=6){
  const selected=mode;note.textContent='Loading '+labels[selected]+'…';
  const candidate=await getMesh(selected);if(selected!==mode)return;
  mesh=candidate;count=mesh.length/6;if(gl){gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,mesh,gl.STATIC_DRAW);}note.textContent=labels[mode];draw();return;
 }
 xyz=[];
 box(87,77,-.62,203,181,1,1,0,0,1,ground);
 // Schematic landscape in the open courts only (not an imported landscape plan).
 box(62,112,-.04,61,34,.12,1,0,0,1,lawn);
 box(109,63,-.04,45,40,.12,1,0,0,1,lawn);
 box(95,93,-.02,108,4,.12,1,0,0,1,paving);
 for(const [x,y] of [[42,116],[82,118],[43,104],[75,102],[100,76],[123,72],[111,52],[134,54],[9,50],[180,65],[180,90],[130,144],[4,72]])tree(x,y,5.5);
 const source=mode===0?original:proposal;for(let i=0;i<source.length;i+=3)xyz.push(source[i]/100,source[i+1]/100,source[i+2]/100,...concrete);
 if(mode)for(const b of data.bays){
  const [x,y,dx,dy,nx,ny,w,z0,z1,sourceType,lvl]=b,H=z1-z0;
  let type=sourceType;if(mode===4&&x>49&&x<85&&ny<-.90&&Math.abs(y-132.94)<.5&&lvl<4)type=2;
  const add=(u,dep,z,width,depth,height,color)=>box(x+u*dx+dep*nx,y+u*dy+dep*ny,z,width,depth,height,dx,dy,nx,ny,color);
  const tropical=mode>=2,shallow=type===1||type===2||type===5;
  if(type===3){add(0,-.12,(z0+z1)/2,w,.34,H,white);continue;}
  if(type===0){
   // Recessed ground floor, white pilotis and an opening at courtyard paths.
   add(0,-.40,z1-.32,w,.38,.54,white);
   const open=(Math.abs(x-62)<2.5&&y>55&&y<100)||(Math.abs(x-109)<2.5&&y>95&&y<125);
   if(!open)add(0,-.54,(z0+z1-.62)/2,w-.14,.14,H-.72,glazed);
   add(-w/2+.18,-.12,(z0+z1)/2,.35,.56,H,white);
   if(!open)add(.0,-.44,(z0+z1-.72)/2,.055,.12,H-.72,frame);
   continue;
  }
  if(type===2){
   add(0,-.38,(z0+z1)/2,w-.06,.12,H-.05,glazed);
   add(-w/2+.08,-.17,(z0+z1)/2,.15,.30,H,white);
   add(.0,-.19,(z0+z1)/2,.07,.19,H,frame);
   add(0,-.12,z1-.12,w,.28,.24,white);
   if(tropical)add(0,.16,z1-.16,w,mode===3?1.12:.78,.17,white);
   continue;
  }
  let sill=shallow?.52:.92,head=shallow?.42:.49;
  let recess=mode===3?.62:tropical?.42:.24, fin=mode===3?(shallow?1:1.65):mode===4?(shallow?.42:.85):tropical?(shallow?.65:1.10):(shallow?.32:.62);
  if(type===5){sill=.48;head=.32;}
  add(0,-.06,z0+sill/2,w-.025,.30,sill,white);
  add(0,-.06,z1-head/2,w-.025,.30,head,white);
  add(0,-recess,(z0+sill+z1-head)/2,w-.10,.10,H-sill-head,shallow?glazed:glass);
  add(-w/2+.14,-.05,(z0+z1)/2,.30,.44,H,white);
  add(0,-recess+.07,(z0+sill+z1-head)/2,.055,.13,H-sill-head,frame);
  add(0,-recess+.07,z0+sill+(H-sill-head)*.64,w-.19,.12,.055,frame);
  add(-w/2+.16,fin/2-.12,(z0+sill+z1-head)/2,.19,fin,H-sill-head,white);
  if(tropical){
   add(0,.25,z1-.20,w-.025,mode===3?(shallow?1.1:1.55):(shallow?.70:1.10),.19,white);
  } else if(!shallow)add(0,.12,z1-.18,w-.025,.55,.16,white);
  // Fine panel joint through the white bands; subtle, not an ornamental stripe.
  add(w*.16,.102,z0+sill/2,.020,.018,sill-.025,joint);
  add(w*.16,.102,z1-head/2,.020,.018,head-.025,joint);
 }
 if(mode){
  const left=mode===4?48.6:57.64,right=mode===4?85.2:77.65,frameW=mode===4?1.45:mode===5?1.2:.95,depth=mode===4?1.35:mode===5?1.2:.88;
  for(const x of [left,right])box(x,132.48,7.62,frameW,depth,15.24,1,0,0,1,white);
  box((left+right)/2,132.48,15.0,right-left+frameW,depth,.90,1,0,0,1,white);
  if(mode===5){
   box(67.645,128.1,4.38,24,9,.42,1,0,0,1,white);
   for(const x of [56.1,79.2])box(x,124.1,2.08,.60,.62,4.16,1,0,0,1,white);
   for(const x of [55.9,79.4])box(x,130.9,7.55,.72,3.6,15.10,1,0,0,1,white);
  }
 }
 count=xyz.length/6;mesh=new Float32Array(xyz);if(gl){gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,mesh,gl.STATIC_DRAW);}xyz=[];note.textContent=labels[mode];draw();
}
// A depth-buffered software rasterizer provides the same orbit and camera
// controls when a device or browser does not expose WebGL.
function drawSoftware(){
 const w=canvas.width,h=canvas.height,im=ctx.createImageData(w,h),rgba=new Uint32Array(im.data.buffer),zbuf=new Float32Array(w*h);
 rgba.fill(0xffeff1ed);zbuf.fill(-1e9);
 const cy=Math.cos(yaw),sy=Math.sin(yaw),ce=Math.cos(elev),se=Math.sin(elev),cx=ce*cy,cyv=ce*sy,cz=se,ux=-se*cy,uy=-se*sy,uz=ce;
 let half=115/zoom,aspect=w/h;if(aspect<1.3)half*=1.3/aspect;
 const scl=h/(2*half),ox=w/2,oy=h/2;
 const px=[],py=[],pz=[];
 const tx=target[0],ty=target[1],tz=target[2],v=mesh;
 for(let i=0;i<v.length;i+=18){
  if(Math.max(v[i+1],v[i+7],v[i+13])<clipY)continue;
  for(let j=0;j<3;j++){let k=i+j*6,x=v[k]-tx,y=v[k+1]-ty,z=v[k+2]-tz;px[j]=ox+(-sy*x+cy*y)*scl;py[j]=oy-(ux*x+uy*y+uz*z)*scl;pz[j]=cx*x+cyv*y+cz*z;}
  let minX=Math.max(0,Math.floor(Math.min(...px))),maxX=Math.min(w-1,Math.ceil(Math.max(...px))),minY=Math.max(0,Math.floor(Math.min(...py))),maxY=Math.min(h-1,Math.ceil(Math.max(...py)));
  if(minX>maxX||minY>maxY)continue;
  let ax=px[1]-px[0],ay=py[1]-py[0],bx=px[2]-px[0],by=py[2]-py[0],det=ax*by-ay*bx;if(Math.abs(det)<.005)continue;
  let abx=v[i+6]-v[i],aby=v[i+7]-v[i+1],abz=v[i+8]-v[i+2],acx=v[i+12]-v[i],acy=v[i+13]-v[i+1],acz=v[i+14]-v[i+2];
  let nx=aby*acz-abz*acy,ny=abz*acx-abx*acz,nz=abx*acy-aby*acx,l=Math.hypot(nx,ny,nz);if(l<1e-10)continue;
  let sign=nx*cx+ny*cyv+nz*cz<0?-1:1;let lum=.65+.35*Math.max(0,sign*(-.52*nx-.4*ny+.76*nz)/l);
  let color=(255<<24)|(Math.min(255,Math.round(v[i+5]*lum*255))<<16)|(Math.min(255,Math.round(v[i+4]*lum*255))<<8)|Math.min(255,Math.round(v[i+3]*lum*255));
  const inv=1/det,dza=pz[1]-pz[0],dzb=pz[2]-pz[0];
  for(let y=minY;y<=maxY;y++){
   let ry=y+.5-py[0],rx=minX+.5-px[0],a=(rx*by-ry*bx)*inv,b=(ax*ry-ay*rx)*inv,da=by*inv,db=-ay*inv,idx=y*w+minX;
   for(let x=minX;x<=maxX;x++,idx++,a+=da,b+=db){if(a>=-.001&&b>=-.001&&a+b<=1.001){if(v[i+1]+a*(v[i+7]-v[i+1])+b*(v[i+13]-v[i+1])<clipY)continue;let z=pz[0]+a*dza+b*dzb;if(z>zbuf[idx]){zbuf[idx]=z;rgba[idx]=color;}}}
  }
 }
 ctx.putImageData(im,0,0);
}
let pending=false;
function draw(){if(pending||!mesh)return;pending=true;requestAnimationFrame(()=>{pending=false;renderFrame();});}
function renderFrame(){
 const r=canvas.getBoundingClientRect(),pr=gl?Math.min(window.devicePixelRatio||1,1.8):Math.min(1,900/Math.max(r.width,1));const cw=Math.max(1,Math.round(r.width*pr)),ch=Math.max(1,Math.round(r.height*pr));if(canvas.width!==cw||canvas.height!==ch){canvas.width=cw;canvas.height=ch;}
 if(!gl){drawSoftware();return;}
 gl.viewport(0,0,canvas.width,canvas.height);
 gl.clearColor(.91,.93,.94,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const cy=Math.cos(yaw),sy=Math.sin(yaw),ce=Math.cos(elev),se=Math.sin(elev);gl.uniform3fv(loc.rightV,[-sy,cy,0]);gl.uniform3fv(loc.upV,[-se*cy,-se*sy,ce]);gl.uniform3fv(loc.camV,[ce*cy,ce*sy,se]);gl.uniform3fv(loc.target,target);
 const aspect=canvas.width/canvas.height;let half=115/zoom;if(aspect<1.3)half*=1.3/aspect;gl.uniform2fv(loc.scale,[half*aspect,half]);gl.uniform1f(loc.clipY,clipY);
 gl.drawArrays(gl.TRIANGLES,0,count);
}
const views={court:[-1.08,.48,1.35,[87,77,10]],opposite:[2.18,.48,1.39,[87,77,10]],long:[1.57,.065,2.0,[65,137,15]],top:[-1.57,1.565,1.13,[87,77,0]],detail:[1.52,.12,4.6,[66,153,14]],reset:[-1.08,.48,1.35,[87,77,10]]};
const viewsC={reset:[-1.08,.55,1.24,[85,82,8]],court:[-1.08,.55,1.24,[85,82,8]],opposite:[2.18,.48,1.16,[85,82,8]],site:[-1.08,.68,.81,[85,24,6]],top:[-Math.PI/2,1.565,.81,[85,24,0]],arrival:[-1.43,.40,3.0,[28,35,4]],courtA:[-1.08,.47,2.4,[60,113,7]],courtB:[-1.08,.50,2.7,[119,67,5]],j1:[-1.10,.42,4.0,[20,138,11]],j2:[-1.08,.43,4.2,[24,83,9]],j3:[-1.08,.40,4,[152,33,9]],long:[-1.57,.06,1.8,[84,91,14]],detail:[-1.2,.18,4.0,[66,132,15]]};
const viewsD={...viewsC,reset:[-1.08,.55,1.24,[85,82,9]],court:[-1.08,.55,1.24,[85,82,9]],long:[-1.57,.045,2.7,[61,134,16]],roof:[-1.57,1.565,1.40,[87,77,5]],j1:[-1.10,.40,3.75,[20,138,19]],j2:[-1.08,.45,3.95,[24,83,10]],j3:[-1.08,.38,3.8,[104,133,19]],j4:[-1.08,.45,3.75,[147,108,10]],j5:[-1.08,.40,4.0,[152,33,9]]};
const viewsP={...viewsD,reset:[-1.15,.65,2.6,[30,29,5]],arrival:[-1.15,.65,2.6,[30,29,5]],plazaTop:[-1.57,1.565,2.7,[28,26,2]],water:[-1.4,.39,4.5,[9,30,2.5]],stair:[-1.55,.35,3.5,[35,32,4]]};
const viewsN={...viewsP,reset:viewsD.court,court:viewsD.court,site:[-1.08,.68,.81,[85,24,6]],top:[-1.57,1.565,.81,[85,24,0]]};
function camera(k){clipY=mode>=7&&k==='long'?115:-10000;const v=(mode>=14?viewsN:mode===10?viewsP:mode>=7?viewsD:mode===6?viewsC:views)[k];if(v){[yaw,elev,zoom,target]=v;draw();}}
const selector=root.querySelector('#study-select');
function setControls(){selector.value=String(mode);root.querySelectorAll('[data-c-only]').forEach(x=>x.hidden=mode<6);root.querySelectorAll('[data-d-only]').forEach(x=>x.hidden=mode<7);root.querySelectorAll('[data-p-only]').forEach(x=>x.hidden=mode!==10&&mode<14);}
function changeMode(n){mode=n;setControls();camera('reset');history.replaceState(null,'','?mode='+mode);build().catch(error=>{console.error(error);note.textContent='Could not load this model — use the render gallery or try again.';});}
selector.addEventListener('change',()=>changeMode(Number(selector.value)));
root.querySelectorAll('[data-view]').forEach(el=>el.addEventListener('click',()=>camera(el.dataset.view)));
document.querySelectorAll('[data-switch]').forEach(el=>el.addEventListener('click',()=>{changeMode(Number(el.dataset.switch));if(el.dataset.camera)camera(el.dataset.camera);}));
root.querySelectorAll('[data-zoom]').forEach(el=>el.addEventListener('click',()=>{zoom=Math.min(12,Math.max(.5,zoom*(el.dataset.zoom==='in'?1.25:.8)));draw();}));
let drag=null;
canvas.addEventListener('pointerdown',e=>{clipY=-10000;drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);});
canvas.addEventListener('pointermove',e=>{if(drag){yaw-=(e.clientX-drag[0])*.009;elev=Math.min(1.565,Math.max(.025,elev+(e.clientY-drag[1])*.008));drag=[e.clientX,e.clientY];draw();}});
canvas.addEventListener('pointerup',()=>drag=null);canvas.addEventListener('pointercancel',()=>drag=null);
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.min(12,Math.max(.5,zoom*Math.exp(-e.deltaY*.001)));draw();},{passive:false});
new ResizeObserver(draw).observe(canvas);
setControls();camera(params.get("view")||"reset");await build();
})().catch(error=>{console.error(error);const root=document.getElementById('kepz-3d');root.querySelector('canvas').style.display='none';const im=root.querySelector('#kepz-static');im.hidden=false;im.style.display='block';im.src='/assets/next-study/P2/campus.webp';root.querySelector('#kepz-error').hidden=false;root.querySelectorAll('button,select').forEach(b=>b.disabled=true);});