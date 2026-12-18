import os,sys,math,time
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'video_lib'))
import moderngl as gl,numpy as np,av
from PIL import Image,ImageFont,ImageDraw
g=gl.create_standalone_context()
print(g.info['GL_RENDERER'],flush=True)
geo=np.load(R/'campus18.npz');cams=geo['cams'];dur=geo['lengths']
cuts=np.r_[0,np.cumsum(dur)]
order=[0,1,2,3,4,5,6,16,7,8,9,10,11,17,12,13,14,15]
preview='preview' in sys.argv
w,h=(960,540) if preview else (2304,1296)
vert="""#version 330
in vec3 pos,norm;
in vec4 mat,ins;
uniform mat4 VP;
uniform float mirror;
out vec3 P,N;
flat out vec4 M;
void main(){
 float a=ins.w;
 mat3 rot=mat3(cos(a),sin(a),0,-sin(a),cos(a),0,0,0,1);
 P=rot*pos*ins.z+vec3(ins.xy,0);
 N=rot*norm;M=mat;
 gl_Position=VP*vec4(P.xy,P.z*mirror,1);
}"""
common="""
uniform sampler2D tex;
uniform float night;
uniform vec3 eye,light;
uniform float tick,dusk;
float grainTex(vec2 p){return texture(tex,(p+.5)*.001953125).r;}
float fbm(vec2 p){return .52*grainTex(p)+.27*grainTex(p*2.14)+.14*grainTex(p*4.31)+.07*grainTex(p*9.1);}
vec3 sky(vec3 v){
 vec3 low=mix(vec3(.925,.926,.89),vec3(1,.71,.45),dusk);
 vec3 high=mix(vec3(.135,.458,.785),vec3(.29,.355,.56),dusk);
 float y=max(0.,v.z);
 vec3 c=mix(low,high,1.-exp(-5.3*y));
 vec2 uv=v.xy*4./(y+.09)+vec2(tick*.042,0.);
 float b=.62*fbm(uv*.55)+.285*fbm(uv*2.3)+.095*fbm(uv*8.2);
 float cloud=smoothstep(.466,.63,b)*smoothstep(.02,.21,y);
 c=mix(c,mix(vec3(1.,.99,.95),vec3(1.,.82,.7),dusk),cloud*.9);
 float s=max(0.,dot(v,light));
 c=mix(c,vec3(.02,.065,.164)+vec3(.54,.37,.27)*exp(-y*7.),night);return c+vec3(1,.76,.43)*(1.-night)*(.4*pow(s,22.)+.45*pow(s,450.)+1.6*pow(s,5500.));
}
"""
frag="""#version 330
in vec3 P,N; flat in vec4 M;
out vec4 color;
uniform sampler2DShadow shadow;
uniform sampler2D reflected;
uniform mat4 lightVP;
uniform vec2 res;
uniform float mirror;
"""+common+"""
float getShadow(vec3 n){
 vec3 uv=(lightVP*vec4(P+.09*n,1)).xyz*.5+.5;
 if(min(uv.x,uv.y)<0.||max(uv.x,uv.y)>1.)return 1.;
 float b=.00013+.00018*(1.-abs(dot(light,n)));
 float sum=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)sum+=texture(shadow,uv+vec3(vec2(i,j)*.00021,-b));
 return sum/9.;
}
void main(){
 int type=int(M.w+.1);
 vec3 D=P-eye;float dist=length(D);vec3 ray=D/dist;
 vec3 n=normalize(N);
 if(n.z<-.7&&type==3)n=-n;
 if(mirror<0.&&(type==3||P.z<-.1)) discard;
 vec3 c=M.rgb;
 vec2 uv=P.xy+P.z*vec2(.71,1.15);
 float r=grainTex(uv*4.1);
 float b=fbm(uv*.16);
 float sun=max(0.,dot(n,light));
 bool room=P.x < -4000.;
 vec2 local=vec2(P.x+round(-P.x/100.)*100.,-P.y);
 float shadowing=type==5?1.:getShadow(n);
 vec3 ambient=vec3(.52,.63,.755)*(.86+n.z*.16);
 vec3 warm=mix(vec3(.61,.515,.375),vec3(.75,.428,.191),dusk);
 vec3 lighting=ambient+warm*sqrt(sun)*shadowing;
 if(!room && type==0 && n.z>.8 && M.r<.29 && M.b>.29){
  c*=.89+.11*fbm(uv*.75)+.045*sin(P.y*16.);
 }
 if(room){
  float f=.5+.5*sin(local.y*2.441);
  float fill=clamp(.86+local.x*.033,.62,1.);
  c*=.98+.02*r;
  lighting=vec3(.94,.95,.988)*(fill+max(n.z,0.)*.087)+vec3(.11,.095,.064)*(.33+f*.66);
  lighting+=vec3(.33,.29,.23)*max(0.,n.x)*.71;
  if(type==7)c*=.82+.22*b+.099*grainTex(uv*vec2(3.,69.));
  if(type==8){
    vec2 st=vec2(local.x+.125,P.z-1.172);
    float grid=min(abs(fract(st.x*14.)-.5),abs(fract(st.y*14.)-.5));
    float a=abs(st.y-.13*sin(st.x*32.+tick*4.));
    float d=abs(st.y-.059*cos(st.x*48.+tick*3.)+.022);
    c=vec3(.015,.091,.13)+vec3(.05,.15,.15)*step(grid,.03);
    c+=vec3(.28,.94,.86)*exp(-a*185.)+vec3(.96,.7,.11)*exp(-d*199.);
  }
  if(type==9)c*=1.24+.22*sin(tick*4.);
  if(type==10)c=vec3(.85,.94,1.)-.25*fbm(local*.39+P.z*.27);
 }
 if(type==12){
  float u=(P.x+P.y)*.73;
  float line=max(step(.985,fract(P.z*.807)),step(.991,fract(u)));
  c*=.946+.068*grainTex(uv*6.)-.052*line;
 }
 if(type==13){
  vec2 q=vec2((P.y-P.x*.73)*4.,P.z*9.);
  q.x+=.5*mod(floor(q.y),2.);
  c*=.745+.218*grainTex(floor(q))+.08*r;
  c+=.084*max(step(.933,fract(q.y)),step(.966,fract(q.x)));
 }
 if(type==14||type==18){
  vec2 q=vec2(P.x*1.6,P.y*.85);
  c*=.88+.095*grainTex(floor(q))+.074*grainTex(q*24.)-.096*max(step(.987,fract(q.y)),step(.978,fract(q.x)));
 }
 if(type==15||type==17){
  vec3 refl=reflect(ray,n);
  float clouds=fbm(vec2(refl.y*15.,refl.z*28.));
  float row=grainTex(floor(P.xy*1.4)+floor(P.z*.65));
  float treeline=-.114+.181*fbm(vec2(refl.y*25.,.3));
  float tree=1.-smoothstep(treeline-.015,treeline+.006,refl.z);
  vec3 view=mix(vec3(.61,.74,.78)*(.68+.33*clouds),vec3(.101,.191,.139)*(.8+.51*r),tree);
  c=mix(c,view,type==15?.66:.24)*(.74+.31*row);
  lighting=vec3(.94,.93,.95);if(type==15)c=mix(c,vec3(.22,.317,.315),.22);
 }
 if(type==16){
  c=vec3(1.,.787,.333);
  lighting=vec3(1.,.988,.91)*(.99+.34*max(0.,n.z)+.16*sun+.08*sin(P.z*14.));
  if(abs(n.z)>.53)lighting*=.73;
 }
 if(type==19){
  c*=.89+.19*grainTex(uv*21.)+.069*fbm(uv*.16);
 }
 if(type==20){
  float a=fbm(uv*vec2(1.5,4.)+.43*sin(P.z*7.3));
  c*=.65+.54*a+.19*grainTex(uv*25.);
  c+=vec3(.124,.13,.114)*smoothstep(.548,.67,a);
  lighting+=.057;
 }
 if(type==11)c*=.69+.37*fbm(uv*3.25)+.28*grainTex(uv*67.);
 if(type==4){
  float l=fbm(uv*3.5);
  float canopy=.42*l+.29*grainTex(uv*11.)+.29*grainTex(uv*23.);
  if(canopy<.468)discard;
  c=mix(c,vec3(.22,.29,.115),.23);
  c*=.32+.43*l+.55*r+.36*b;
  lighting=vec3(.39,.45,.52)+warm*(.27+.79*sun+.27*r)*(.26+.74*shadowing);
  c+=vec3(.17,.13,.03)*max(0.,l-.5)*3.;
 }else if(type==2){
  c=mix(c,vec3(.66,.64,.32),smoothstep(.39,.76,fbm(uv*.084))*.74);
  c*=.69+.32*b+.18*r+.14*grainTex(uv*.8);c=mix(c,vec3(.245,.36,.135),.21);
 }else if(type==1){
  vec3 R=reflect(ray,n);
  c=mix(c,sky(R)*vec3(.48,.55,.60),.38);
  c*=.48+.61*grainTex(floor(P.xy*.44)+floor(P.z*.26))+.18*b;
  lighting=vec3(.78,.91,1.04)*(.79+.19*shadowing+.13*sun);
  c+=vec3(.28,.145,.055)*smoothstep(.74,.86,grainTex(floor(P.xy*.42)+floor(P.z*.26)))*dusk;
 }else if(type==5){
  float k=fbm(P.xy*.032+P.z*.024);
  c=mix(c,vec3(.59,.55,.46),smoothstep(.52,.78,k)*.75);
  lighting=vec3(.35,.47,.59)+warm*sun*.58;
  c*=.47+.51*b+.26*r+.22*k; c=mix(c,vec3(.235,.33,.37),.31);
 }else if(type==3){
  vec2 screen=gl_FragCoord.xy/res;
  float a=fbm(uv*vec2(.93,6.)+tick*.58);
  vec2 off=vec2(r-.5,a-.5)*vec2(.007,.054)*clamp(160./dist,.32,1.1);
  vec3 refl=texture(reflected,clamp(screen+off,.002,.998)).rgb;
  float fres=pow(1.-abs(ray.z),3.);
  c=mix(vec3(.132,.332,.344),refl,.41+.48*fres);
  c+=.084*(a-.5)+.036*(r-.5);
  float sparkle=dot(reflect(ray,normalize(vec3(off*7.,1.))),light);
  c+=vec3(1,.8,.5)*1.45*pow(max(0.,sparkle),1300.);
  lighting=vec3(1.);
 }else{
  c*=room?.978+.03*b+.012*r:.911+.088*b+.065*r;
  if(type==6)c*=.91+.14*grainTex(uv*1.2);
 }
 c*=lighting;
 if(!room && type!=3){
  c*=mix(vec3(1.),vec3(.24,.36,.57),night);
  if(type==1){
   float lit=smoothstep(.53,.6,grainTex(floor(P.xy*.4)+floor(P.z*.258)));
   c+=vec3(1.,.71,.31)*lit*(.75+.25*b)*night;
  }
  if(type==9)c=vec3(1.,.91,.61);
  if(night>.01 && abs(P.x-1068.)<23.&&P.z<.6){
   vec2 nearLight=vec2(abs(P.x-1068.)-16.,mod(P.y+835.+16.,32.)-16.);
   c+=vec3(.86,.62,.30)*exp(-length(nearLight)*.19)*night;
  }
 }
 if(type==3)c*=mix(vec3(1.),vec3(.47,.65,.86),night);
 if(type==5)c=mix(c,vec3(.16,.285,.25),.23);
 float fog=1.-exp(-dist*(.00061+.00039*dusk)* (type==5?1.09:1.));
 vec3 mist=mix(vec3(.714,.835,.943),vec3(.95,.715,.536),dusk);
 mist=mix(mist,vec3(.11,.195,.33),night);
 c=mix(c,mist,fog);
 if(!room && type==0 && n.z>.92 && M.b>.32 && M.r<.33){
  float tile=abs(fract(dot(P.xy,vec2(1.7,.02)))-.5);
  c+=.037*smoothstep(.21,.43,tile);
 }
 if(type==4)c*=.95+.23*smoothstep(.4,.65,b);
 if(room && type!=8 && type!=9 && type!=10){
  float window=mod(local.y+1.2*local.x+.36*P.z,1.33);
  float bounce=smoothstep(-3.,6.,local.x);
  c+=vec3(.113,.096,.06)*bounce*smoothstep(.08,.27,window)*(1.-smoothstep(1.,1.27,window));
 }
 if(type==5){
  float w=fbm(P.xy*.0081+P.z*.008);
  c=mix(c,mist,.37*exp(-abs(P.z-37.-51.*w)/46.)*(.48+w));
 }
 if(!room && type==2)c*=1.-.132*smoothstep(0.,1.,grainTex(P.xy*.032));
 
 color=vec4(c,1.);
}"""
quad="""#version 330
out vec2 uv;
void main(){vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=a;gl_Position=vec4(a*2.-1.,0,1);}"""
skyp=g.program(vertex_shader=quad,fragment_shader="""#version 330
in vec2 uv;
uniform mat4 inv;
uniform float mirror;
out vec4 color;
"""+common+"""
void main(){vec4 mid=inv*vec4(uv*2.-1.,0,1);vec3 d=normalize(mid.xyz/mid.w-eye);d.z*=mirror;color=vec4(sky(d),1);}
""")
skyg=g.vertex_array(skyp,[])
main=g.program(vertex_shader=vert,fragment_shader=frag)
dep=g.program(vertex_shader=vert,fragment_shader="""#version 330
flat in vec4 M;
void main(){if(M.w==3.)discard;}""")
post=g.program(vertex_shader=quad,fragment_shader="""#version 330
in vec2 uv;out vec4 color;uniform sampler2D picture;uniform sampler2D textLayer;
uniform float opacity,fade;
uniform sampler2D zz;
uniform float depthScale;float z(vec2 q){return depthScale/(1.00009-texture(zz,q).r);}
void main(){
 vec2 d=1./vec2(textureSize(picture,0));
 vec3 c=texture(picture,uv).rgb;
 vec3 horizontal=texture(picture,uv+vec2(d.x,0)).rgb+texture(picture,uv-vec2(d.x,0)).rgb;
 vec3 vertical=texture(picture,uv+vec2(0,d.y)).rgb+texture(picture,uv-vec2(0,d.y)).rgb;
 vec3 avg=.25*(horizontal+vertical);
 c=mix(c,avg,clamp(length(avg-c)*3.,.065,.67));
 float depth=z(uv);float ao=0.;
 for(int i=0;i<10;i++){
  float t=float(i)*2.398;
  vec2 v=vec2(cos(t),sin(t))*d*min(depthScale<.1?8.:25.,max(1.,float(i)*min(108.,depthScale*62.+9.)/depth));
  float a=z(uv+v);float b=z(uv-v);
  float k=depth*.00195;
  ao+=smoothstep(k*.55,k*5.,depth-a)*smoothstep(-6.,-.12,a-depth)*smoothstep(-k*3.,0.,depth-b);
  ao+=smoothstep(k*.55,k*5.,depth-b)*smoothstep(-6.,-.12,b-depth)*smoothstep(-k*3.,0.,depth-a);
 }
 c*=1.-min(.37,ao*(depthScale<.1?.021:.043));
 c=clamp((c-.44)*1.12+.43,0.,1.);
 c=mix(c,vec3(dot(c,vec3(.24,.64,.12))),.105);
 c*=1.-.41*pow(length(uv-.5),2.5);
 c*=1.-.51*smoothstep(.70,1.,1.-uv.y);
 vec4 t=texture(textLayer,vec2(uv.x,1.-uv.y));
 c=mix(c,t.rgb,t.a*opacity);
 color=vec4(mix(vec3(.014,.028,.044),c,fade),1);
}""")
show=g.vertex_array(post,[])
def uni(p,k,v):
 if k in p:
  if isinstance(v,np.ndarray) and v.ndim==2:p[k].write(v.T.astype('f4').tobytes())
  else:p[k].value=v
rand=np.random.default_rng(920).integers(0,256,(512,512),dtype='u1')
noise=g.texture((512,512),1,rand.tobytes());noise.use(0)
objects=[]
big=geo['mesh']
outside=big[:,0]>-4000
for j in range(-1,8):
 mesh=(big[~outside] if j==-1 else big[outside]) if j<=0 else geo['tree'+str(j-1)]
 V=g.buffer(mesh.astype('f4').tobytes());ins=geo['ins'+str(j-1)] if j>0 else np.array([[0,0,1,0]],'f4')
 I=g.buffer(ins.tobytes())
 va=g.vertex_array(main,[(V,'3f 3f 4f','pos','norm','mat'),(I,'4f/i','ins')])
 vd=g.vertex_array(dep,[(V,'3f 12x 4f','pos','mat'),(I,'4f/i','ins')])
 objects.append((va,vd,I,ins))
def target(x,y):
 tex=g.texture((x,y),4);tex.repeat_x=tex.repeat_y=False
 return tex,g.framebuffer([tex],g.depth_renderbuffer((x,y)))
ref,rf=target(w//2,h//2);pic=g.texture((w,h),4);pic.repeat_x=pic.repeat_y=False
zmap=g.depth_texture((w,h));zmap.compare_func='';zmap.repeat_x=zmap.repeat_y=False
frame=g.framebuffer([pic],zmap)
out=g.simple_framebuffer((w,h))
deptex=g.depth_texture((4096,4096));deptex.repeat_x=deptex.repeat_y=False;deptex.compare_func='<='
shadow=g.framebuffer(depth_attachment=deptex)
def normalize(v):return v/np.linalg.norm(v)
def look(o,d):
 x=normalize(np.cross(d,[0,0,1]));y=np.cross(x,d);m=np.eye(4);m[:3,:3]=[x,y,-d];m[:3,3]=-m[:3,:3]@o;return m
def camera(a):
 o=a[:3];d=a[3:6];s=a[-1]/18;near=.031 if o[0]<-4000 else .72
 return np.array([[s,0,0,0],[0,s*16/9,0,0],[0,0,-1.00018,-near],[0,0,-1,0]])@look(o,d)
def paint(p,j,o,d):
 for va,vd,I,ins in (objects[:1] if j in [7,8,9] else objects[1:]):
  active=ins
  if len(ins)>1:
   if p is main:
    v=ins[:,:2]-o[:2]
    active=ins[((v@d[:2])>-.1*np.linalg.norm(v,axis=1)-24)&(np.linalg.norm(v,axis=1)<780)]
   if not len(active):continue
   I.write(active.tobytes())
  (va if p is main else vd).render(instances=len(active))
names=['花江校区 · 南门','花江校区','科技楼','正德路','校训石','思贤湖','图书馆','书香桂电','阶梯教室','电子实验台','思援湖运动区','篮球场','彩虹大道','思援湖','相思湖','桂林电子科技大学','花江图书馆','彩虹大道']
subs=['GUILIN UNIVERSITY OF ELECTRONIC TECHNOLOGY','HUAJIANG CAMPUS','SCIENCE AND TECHNOLOGY BUILDING','ZHENGDE ROAD','UNIVERSITY MOTTO','SIXIAN LAKE','UNIVERSITY LIBRARY','READING ROOM','LECTURE HALL','ELECTRONICS LAB','ATHLETICS FIELD','BASKETBALL COURTS','RAINBOW AVENUE','SIYUAN LAKE','XIANGSI LAKE','正 德 厚 学     笃 行 致 新','MAIN ENTRANCE','RAINBOW AVENUE']
def overlay(i):
 img=Image.new('RGBA',(1920,1080))
 dr=ImageDraw.Draw(img)
 def label(x,y,t,font,size,fill='white',anchor='ls'):
  ft=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
  dr.text((x+1,y+2),t,font=ft,anchor=anchor,fill=(11,21,26,115),stroke_width=2,stroke_fill=(17,33,40,75))
  dr.text((x,y),t,font=ft,fill=fill,anchor=anchor)
 if i==15:
  b=Image.open(R/'check.png').convert('RGBA').resize((143,143),Image.Resampling.LANCZOS);img.alpha_composite(b,(889,299))
  label(960,591,names[i],'STXINGKA.TTF',127,anchor='ms')
  label(960,685,subs[i],'simkai.ttf',53,'#fff1cb','ms')
  label(960,995,'J. S. Bach    /    Prelude in C Major, BWV 846','arial.ttf',23,'#e0e5e8','ms')
 else:
  label(114,903,names[i],'STXINGKA.TTF',71 if i==0 else 80)
  dr.rectangle((120,949,176,952),fill='#f5d399')
  label(202,958,subs[i] if i else 'G U E T','arial.ttf',26)
  if i==0:label(119,796,'山 水 桂 电','msyh.ttc',34)
  label(1803,966,('教学空间  ·  三维示意' if 7<=i<=9 else '花江校区  ·  三维重建'),'msyh.ttc',21,'#efefed','rs')
 return g.texture(img.size,4,img.tobytes())
def start(seq):
 i=order[seq]
 global sm,sun,dusk,title
 dusk=[.15,.045,.05,.07,.15,.26,.02,.02,.05,.06,.19,.29,.35,.51,.87,.81,.115,.28][i]
 sun=normalize(np.array([-.86,-.41,.67-dusk*.52]))
 if i in [6,16]:sun=normalize(np.array([.89,-.33,.47]))
 if i==0:sun=normalize(np.array([.38,-.867,.49]))
 if i==17:sun=normalize(np.array([.82,.41,.51]))
 if i==2:sun=normalize(np.array([.68,.69,.69]))
 if i==14:sun=normalize(np.array([-.96,.239,.128]))
 if i==15:sun=normalize(np.array([-.51,.88,.06]))
 center=np.array([[1068,-1711,3],[956,-1100,5],[1119,-1499,13],[1068,-1100,1],[1068,-1176,2],[965,-1216,1],[986,-900,12],[-5000,0,1],[-5100,0,1],[-5200,0,1],[615,-980,5],[521,-976,4],[687,-926,4],[802,-895,4],[1114,-938,4],[1008,-1110,1],[1015,-910,11],[716,-839,3]])[i]
 sz=[51,720,260,320,76,270,291,14,14,9,242,140,207,182,183,745,55,136][i]
 sm=np.diag([1/sz,1/sz,-1/1400,1])@look(center,-sun)
 shadow.use();shadow.clear(depth=1);g.enable(gl.DEPTH_TEST)
 uni(dep,'VP',sm);uni(dep,'mirror',1)
 paint(dep,i,None,None)
 title=overlay(i)
 deptex.use(1);noise.use(0);ref.use(2);pic.use(3);title.use(4);zmap.use(5);uni(post,'zz',5);uni(post,'depthScale',.0155 if i in [7,8,9] else .36)
 for p in (main,skyp):
  for k,v in dict(lightVP=sm,light=tuple(sun),night=(.71 if i==15 else 0.),dusk=dusk,shadow=1,tex=0,reflected=2,res=(w,h)).items():uni(p,k,v)
 uni(post,'picture',3);uni(post,'textLayer',4)
def draw(j):
 seq=np.searchsorted(cuts,j,side="right")-1;u=j-cuts[seq];i=order[seq];length=dur[seq];vp=camera(cams[j]);o=cams[j,:3];d=cams[j,3:6]
 for mirror,F in ([(1,frame)] if 7<=i<=9 else [(-1,rf),(1,frame)]):
  F.use();F.clear(.31,.49,.67,1)
  for p in (main,skyp):
   for k,v in dict(eye=tuple(o),tick=j/24,mirror=mirror).items():uni(p,k,v)
  uni(skyp,'inv',np.linalg.inv(vp));g.disable(gl.DEPTH_TEST);skyg.render(vertices=3);g.enable(gl.DEPTH_TEST)
  uni(main,'VP',vp);paint(main,i,o,d)
 out.use();g.disable(gl.DEPTH_TEST)
 uni(post,'opacity',max(0,min(1,(u-6)/14,(length-1-u)/13)))
 uni(post,'fade',min(1,(u+1)/(17 if i==0 else 1),(length-u)/(22 if i==15 else 1)))
 show.render(vertices=3)
 return np.frombuffer(out.read(components=3,alignment=1),'u1').reshape(h,w,3)[::-1].copy()
if __name__=='__main__':
 t=time.time()
 if not preview:
  container=av.open(str(R/'raw18.mp4'),'w',options={'movflags':'+faststart'})
  stream=container.add_stream('libx264',rate=24);stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p';stream.options={'crf':'17','preset':'fast','threads':'5'}
 for i in range(18):
  start(i)
  for k in ([11,dur[i]//2,dur[i]-12] if preview else range(dur[i])):
   j=cuts[i]+k;array=draw(j)
   if preview or k==dur[i]//2: Image.fromarray(array).save(R/('hu%02d-%03d.jpg'%(i,k)),quality=95)
   if not preview:
    f=av.VideoFrame.from_ndarray(array,format='rgb24');f=f.reformat(1920,1080,format='yuv420p',interpolation='LANCZOS');f.pts=int(j)
    for pkt in stream.encode(f):container.mux(pkt)
   if k%30==0:print(i,k,round(time.time()-t,2),flush=True)
  title.release()
 if not preview:
  for pkt in stream.encode():container.mux(pkt)
  container.close()




