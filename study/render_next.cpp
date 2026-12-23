#include <bits/stdc++.h>
using namespace std;
struct V {float x,y,z; V operator+(V o)const{return{x+o.x,y+o.y,z+o.z};} V operator-(V o)const{return{x-o.x,y-o.y,z-o.z};} V operator*(float a)const{return{x*a,y*a,z*a};}};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} V norm(V a){float n=sqrt(dot(a,a));return n>1e-8?a*(1/n):V{0,0,0};}
struct Tri{V p[3],col;};struct Cam{V right,up,dir,target;int w,h;float scale;};
Cam camera(V focus,float yaw,float elev,float span,int w,int h){float cy=cos(yaw),sy=sin(yaw),se=sin(elev),ce=cos(elev);return {{-sy,cy,0},{-se*cy,-se*sy,ce},{ce*cy,ce*sy,se},focus,w,h,w/span};}
V project(const Cam &c,V p){V d=p-c.target;return{c.w*.5f+dot(d,c.right)*c.scale,c.h*.5f-dot(d,c.up)*c.scale,dot(d,c.dir)};}
const float NEG=-1e20;vector<Tri> tris;
template<class F>void raster(V a,V b,V c,int w,int h,F fn){
 int x0=max(0,(int)floor(min({a.x,b.x,c.x}))),x1=min(w-1,(int)ceil(max({a.x,b.x,c.x}))),y0=max(0,(int)floor(min({a.y,b.y,c.y}))),y1=min(h-1,(int)ceil(max({a.y,b.y,c.y})));
 if(x0>x1||y0>y1)return;
 float ax=b.x-a.x,ay=b.y-a.y,bx=c.x-a.x,by=c.y-a.y,det=ax*by-ay*bx;
 if(abs(det)<.0001)return;float inv=1/det,du=by*inv,dv=-ay*inv;
 for(int y=y0;y<=y1;y++){float ry=y+.5f-a.y,rx=x0+.5f-a.x,u=(rx*by-ry*bx)*inv,v=(ax*ry-ay*rx)*inv;for(int x=x0;x<=x1;x++,u+=du,v+=dv)if(u>=-.00001&&v>=-.00001&&u+v<=1.00001)fn(x,y,u,v,a.z+u*(b.z-a.z)+v*(c.z-a.z));}
}
uint8_t srgb(float c){return(uint8_t)clamp(round(pow(clamp(c,0.f,1.f),1/2.2f)*255),0.f,255.f);}
int main(int argc,char**argv){
 if(argc<3)return 1;ifstream in(argv[1],ios::binary);uint32_t n;in.read((char*)&n,4);tris.resize(n);in.read((char*)tris.data(),n*sizeof(Tri));cerr<<"tris "<<n<<"\n";
 Cam light=camera({85,25,4},-2.23,.88,330,3000,3000);
 vector<float> shadow(light.w*light.h,NEG);
 for(auto &t:tris){V a=project(light,t.p[0]),b=project(light,t.p[1]),c=project(light,t.p[2]);raster(a,b,c,light.w,light.h,[&](int x,int y,float u,float v,float z){float &d=shadow[y*light.w+x];if(z>d)d=z;});}
 struct View{string name;V target;float yaw,elev,span;int w,h;float clip;};
 vector<View> facade={
 {"elevation",{61,134,16},-M_PI/2,.018f,114,1500,820,115},
 {"campus",{86,77,9},-1.08f,.55f,238,1440,1000,-1e5},
 {"roof",{87,77,5},-M_PI/2,1.5707f,190,1400,1280,-1e5},
 {"opposite",{86,77,9},2.10f,.48f,238,1440,1000,-1e5},
 {"entry",{33,38,7},-1.43f,.20f,86,1400,940,-1e5}
 };
 vector<View> plaza={
 {"plaza-axon",{30,28,4},-1.15f,.63f,96,1440,1000,-1e5},
 {"plaza-top",{27.5,25.7,1},-M_PI/2,1.5707f,82,1300,1220,-1e5},
 {"campus",{85,24,5},-1.08f,.68f,304,1440,1100,-1e5},
 {"site-top",{85,24,0},-M_PI/2,1.5707f,235,1300,1550,-1e5},
 {"arrival",{31,29,4},-1.55f,.19f,87,1400,950,-1e5},
 };
 vector<View> details={
 {"j1",{19,138,19},-1.22f,.38f,47,1200,900,-1e5},
 {"j2",{22,83,10},-1.07f,.44f,45,1200,900,-1e5},
 {"j3",{104,135,18},-1.08f,.39f,47,1200,900,-1e5},
 {"j4",{147,106,9.2},-1.10f,.43f,43,1200,900,-1e5},
 {"j5",{152,33,9.5},-1.10f,.40f,45,1200,900,-1e5},
 {"public-court",{61,110,7},-1.08f,.52f,89,1400,960,-1e5},
 {"semi-court",{119,67,5},-1.08f,.52f,84,1400,960,-1e5}
 };
 vector<View> views=(argc>3 && string(argv[3])!="facade")?plaza:facade;
 if(argc>3 && string(argv[3])=="recommend")views.insert(views.end(),details.begin(),details.end());
 for(auto &v:views){
  Cam c=camera(v.target,v.yaw,v.elev,v.span,v.w*2,v.h*2);int sz=c.w*c.h;vector<float> depth(sz,NEG);vector<uint8_t> pix(sz*3);
  for(int y=0;y<c.h;y++)for(int x=0;x<c.w;x++){int i=(y*c.w+x)*3;float p=float(y)/c.h;pix[i]=uint8_t(225+7*p);pix[i+1]=uint8_t(229+5*p);pix[i+2]=uint8_t(229+3*p);}
  for(auto &t:tris){
   if(max({t.p[0].y,t.p[1].y,t.p[2].y})<v.clip) continue;
   V n=norm(cross(t.p[1]-t.p[0],t.p[2]-t.p[0]));if(dot(n,c.dir)<0)n=n*-1;
   V a=project(c,t.p[0]),b=project(c,t.p[1]),cc=project(c,t.p[2]); V la=project(light,t.p[0]),lb=project(light,t.p[1]),lc=project(light,t.p[2]);float diffuse=max(0.f,dot(n,light.dir));float ambient=.46f+.12f*max(0.f,n.z);
   raster(a,b,cc,c.w,c.h,[&](int x,int y,float u,float vv,float z){
    int i=y*c.w+x;if(z<=depth[i])return;
    if(v.clip>-1e4 && t.p[0].y+u*(t.p[1].y-t.p[0].y)+vv*(t.p[2].y-t.p[0].y)<v.clip)return;
    depth[i]=z;V lp=la+(lb-la)*u+(lc-la)*vv;int xx=int(lp.x),yy=int(lp.y);float visibility=0;
    for(auto [dx,dy]:{pair{-2,-2},pair{2,-2},pair{-2,2},pair{2,2},pair{0,0}}){
     int px=xx+dx,py=yy+dy;bool visible=px<0||px>=light.w||py<0||py>=light.h||shadow[py*light.w+px]-lp.z<.30f;
     visibility+=visible*.2f;
    }
    float lum=ambient+.43f*diffuse*visibility + .025f*visibility;
    // Muted architectural material light/shade with ambient fill.
    pix[3*i]=srgb(t.col.x*lum);pix[3*i+1]=srgb(t.col.y*lum);pix[3*i+2]=srgb(t.col.z*lum);
   });
  }
  // 2x supersampling, clean lines. 
  string filename=string(argv[2])+"/"+v.name+".ppm";ofstream out(filename,ios::binary);out<<"P6\n"<<v.w<<" "<<v.h<<"\n255\n";
  vector<uint8_t> row(v.w*3);
  for(int y=0;y<v.h;y++){for(int x=0;x<v.w;x++)for(int k=0;k<3;k++){int i=((y*2)*c.w+x*2)*3+k;row[3*x+k]=(pix[i]+pix[i+3]+pix[i+c.w*3]+pix[i+c.w*3+3])/4;}out.write((char*)row.data(),row.size());}
  cerr<<filename<<"\n";
 }
}
