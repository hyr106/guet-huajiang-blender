import bpy, math, numpy as np, random, os, json,sys
from math import sin,cos,pi,exp,sqrt,atan2
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parent
random.seed(42)
rng=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.max_bounces=3
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.render.fps=24;S.render.image_settings.file_format='PNG';S.render.filepath='//GUET_Frames/'
S.world=bpy.data.worlds.new('桂林晴空');S.world.use_nodes=True
nd=S.world.node_tree;bg=nd.nodes.get('Background')
sky=nd.nodes.new('ShaderNodeTexSky');sky.sun_elevation=.55;sky.sun_rotation=2.4;sky.sun_disc=False
nd.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.21
sun=bpy.data.lights.new('日照','SUN');sun.energy=4;sun.angle=.05;sun.color=(1,.88,.69)
so=bpy.data.objects.new('日照',sun);S.collection.objects.link(so);so.rotation_euler=Vector((.55,.73,-.63)).to_track_quat('-Z','Y').to_euler()
G={}
def group(n):
 global C
 if n not in G:
  G[n]=bpy.data.collections.new(n);S.collection.children.link(G[n])
 C=G[n]
group('01  尧山与湖岸')
mats=[];codes=[]
def material(name,col,typ=0):
 rgb=[int(col[i:i+2],16)/255 for i in (0,2,4)]
 m=bpy.data.materials.new(name);m.diffuse_color=(*[a**2.2 for a in rgb],1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value={1:.14,3:.085}.get(typ,.75)
 if typ in (1,3,15,17):p.inputs['Metallic'].default_value=.56
 if typ in (8,9,10):
  p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=3 if typ!=8 else .25
 if typ in (2,3,4,5,6):
  nodes=m.node_tree.nodes;link=m.node_tree.links.new
  no=nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value={2:.28,3:1.8,4:1.8,5:.06,6:.5}[typ]
  tc=nodes.new('ShaderNodeTexCoord');link(tc.outputs['Object'],no.inputs['Vector'])
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.33;bump.inputs['Distance'].default_value=.065 if typ==3 else .25
  link(no.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
 mats.append(m);codes.append((*rgb,typ));return len(mats)-1
wall=material('象牙白','eee9da');tan=material('暖灰','cdb9a2');peach=material('赭石','c58c68');roof=material('瓦灰','454d58');stone=material('石阶','b8b4a7',6);glass=material('蓝灰幕墙','354958',1);black=material('深灰','27313b');grass=material('草坪','789148',2);water=material('湖水','387c87',3);road=material('路面','686968',6)
bark=material('树干','624835');ridge=material('峰林','42664c',5);red=material('朱红','a3311d');gold=material('铜金','ddad51');track=material('塑胶跑道','bc5949',6);pitch=material('球场绿','469552',2);white=material('白漆','f7f5ef')
leaf=[material('树叶'+str(i),v,4) for i,v in enumerate(['356235','719141','5d8030','395b2a','ac5b26','b4381d','cc9038'])]
oak=material('浅橡木','D1A269',7)
ivory=material('暖白漆','F1E8D7')
blue=material('运动蓝','3E81AC')
board=material('墨绿','13413D')
pcb=material('线路板','0B7868')
display=material('示波器','061830',8)
led=material('通电指示','58F5E7',9)
bulb=material('灯箱','FFF3CF',9)
day=material('窗光','E1F3FF',10)
granite=material('校训石','BB9E79',11)
seat=material('教室座椅','315774')
vols=[material('书册'+str(i),col) for i,col in enumerate(['23507A','FFF3DF','637181','C75829','F9E7E5','E8DAB4','B04430','E9E5DF','2F7371','C4B090','422F29','762327','DFE7E7','DEB85D'])]
pale=material('浅灰色石材','deddd6',12)
brick=material('冷灰色面砖','a6a6a1',13)
paver=material('广场地砖','b8b7ae',14)
slab=material('屋面','b7b8b2',14)
lobby=material('入口反射玻璃','35575b',15)
metal=material('香槟金立体字','fad671',16)
libglass=material('细窗带','405061',17)
alloy=material('拉丝金属','b0b6b6')
stairs=material('浅棕石阶','b3a390',18)
concrete=material('混凝土','c4c1b8',12)
asphalt=material('深灰沥青','484e57',19)
trail=material('红色步道','ba7165',19)
ink=material('蓝字','14305c')
honey=material('枫木','dabb79',7)
emerald=material('常青','326129')
green=material('草绿','678b39')
monument=material('青灰天然石','92948b',20)
magenta=material('花红','cc2d6d')
rose=material('花紫','9d2456')
pink=material('花粉','ed6b8a')
v=[];f=[];mi=[]
def face(points,mat):
 i=len(v);v.extend(points);f.append(tuple(range(i,i+len(points))));mi.append(mat)
def finish(name):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,-y,z) for x,y,z in v],[],[q[::-1] for q in f])
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(mi,np.int32))
 mesh.update();o=bpy.data.objects.new(name,mesh);C.objects.link(o);v.clear();f.clear();mi.clear();return o
def box(x,y,z,w,d,h,m,a=0):
 ca=cos(a);sa=sin(a);i=len(v)
 for k in (z,z+h):
  for u,b in ((-1,-1),(1,-1),(1,1),(-1,1)):v.append((x+(u*w*ca-b*d*sa)*.5,y+(u*w*sa+b*d*ca)*.5,k))
 for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
  f.append(tuple(i+t for t in q));mi.append(m)
def strip(p,q,z,w,h,m):
 x,y=p;u,b=q;box((x+u)/2,(y+b)/2,z,math.hypot(x-u,y-b)+.02,w,h,m,atan2(b-y,u-x))
def post(x,y,z,r,h,m,n=8):
 A=[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)]
 B=[(a,b,z+h) for a,b,_ in A]
 for i in range(n):face([A[i-1],A[i],B[i],B[i-1]],m)
 face(B,m)
def pond(name,pts):
 a=np.array(pts,float)
 for _ in range(3):
  b=np.roll(a,-1,axis=0);a=np.stack([a*.77+b*.23,a*.23+b*.77],axis=1).reshape(-1,2)
 face([(x,y,0) for x,y in a],water)
 for i in range(len(a)):strip(a[i-1],a[i],-.06,1.0,.29,stone)
 finish(name)
box(960,1000,-3,5200,5200,2.84,grass)
finish('山麓 · 绿地')
pond('思贤湖',[(858,1285),(938,1232),(1010,1233),(1118,1225),(1190,1150),(1223,1021),(1166,1009),(1140,1066),(1149,1150),(1090,1258),(1010,1314),(915,1300)])
pond('思进湖',[(634,1260),(732,1088),(814,1070),(876,1276)])
pond('相思湖',[(1101,1005),(1101,958),(1139,906),(1128,847),(1176,797),(1212,891),(1212,966)])
pond('思援湖',[(700,1041),(698,925),(730,846),(787,786),(856,727),(779,893),(791,1008)])
pond('思齐湖',[(921,1645),(964,1492),(1042,1493),(1042,1645)])
pond('花江',[(1450,-200),(1344,447),(1399,778),(1694,1268),(1750,2285),(1680,2285),(1616,1303),(1317,750),(1290,410),(1392,-200)])
# limestone hills: radial castellated escarpments
for i in range(93):
 a=6.283*(i%42)/42+rng(-.11,.11);r=rng(1110,1470) if i<42 else rng(1450,1940)
 x=960+cos(a)*r;y=1000+sin(a)*r
 ht=rng(125,365) if i<42 else rng(230,480);w=rng(145,339)
 if i<5:x,y,w,ht=[(1330,1950,180,203),(1433,1880,155,153),(549,1890,162,241),(450,1960,125,152),(1820,933,155,212)][i]
 def peak(t,j):
  b=pi*2*j/46
  rad=w*(.024+1.01*(1-t**.36)**.55+.043*sin(b*6+t)+.018*sin(b*11+3*t)+rng(-.015,.015))
  return x+rad*cos(b)+ht*t*.12,y+rad*sin(b),-8+t*ht*.62+rng(-1.7,1.7)
 prev=None
 for k in range(23):
  row=[peak(1-(1-k/22)**1.45,j) for j in range(46)]
  if prev:
   for j in range(46):face([prev[j-1],prev[j],row[j],row[j-1]],ridge)
  prev=row
 face(row,ridge)
finish('桂北喀斯特 · 远山')
group('02  正德路与环湖道路')
def path(pts,w=13):
 for p,q in zip(pts,pts[1:]):
  strip(p,q,-.12,w+4,.17,stone);strip(p,q,.05,w,.05,road)
  post(*q,-.11,w/2,.216,road,16)
  l=math.dist(p,q)
  for i in range(int(l/9)):
   t=(i+.5)*9/l;box(p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t,.115,4,.21,.023,white,atan2(q[1]-p[1],q[0]-p[0]))
path([(1068,1725),(1068,1214),(1068,812)],35)
path([(186,1129),(480,1092),(760,1052),(921,1010),(1068,1010),(1198,996),(1376,896)],20)
path([(892,1080),(899,1170),(867,1332),(814,1635)])
path([(875,1014),(897,882),(968,805),(1084,785),(1196,799),(1230,936),(1200,1110),(1068,1308)])
path([(628,1282),(810,1291),(1068,1327),(1259,1200),(1370,946),(1310,692),(1277,428),(1450,412)])
path([(796,709),(754,655),(756,521),(797,390),(935,390),(1048,646),(1280,429)])
path([(562,1090),(568,816),(755,652),(946,802)])
for x in [1052.5,1063.9,1072.1,1083.5]:
 box(x,1213,.17,.14,740,.03,white)
for x in [1058,1078]:
 for j in range(840,1670,8):box(x,j,.17,.14,4,.03,white)
for x in [1064.8,1071.2]:
 for j in [912,1120,1401,1552]:box(x,j,.16,.35,125 if j!=912 else 92,.28,stone)
for x in [1052,1084]:
 for y in range(835,1690,32):
  post(x,y,.08,.13,8.8,black);box(x,y,8.72,3,.14,.14,black)
  for d in [-1,1]:box(x+1.3*d,y,8.53,.73,.33,.19,wall)
for y in [1370,1320,1031,987,880]:
 for x in range(1052,1085,2):box(x,y,.14,.88,5,.02,white)
for yy,h in [(1449,92),(1552,127),(918,95),(1122,163)]:box(1068,yy,.13,6,h,.28,grass)
for xx in [1049,1087]:
 for yy in [1230,1258,1286]:
  box(xx,yy,.21,.42,28,1,wall)
  for k in range(7):box(xx,yy-14+k*4,.25,.71,.68,1.2,tan)
finish('正德路 · 迎宾桥与路灯')
# Architectural modules in the local tangent frame
group('03  教学楼群与宿舍')
def building(x,y,w,d,floors,a=0,facade=tan,flat=False,detail=True):
 H=floors*3.86;A=cos(a);B=sin(a)
 def P(i,j,h):return (x+i*A-j*B,y+i*B+j*A,h)
 def part(i,j,z,u,b,h,m):box(*P(i,j,z),u,b,h,m,a)
 part(0,0,-.25,w,d,H+.25,facade)
 for i in [-1,1]:
  for j in range(floors):
   z=j*3.86
   part(0,i*(d/2+.02),z+1.04,w-2,.13,2.26,glass)
   if detail:
    part(0,i*(d/2+.43),z+3.43,w+.37,1.05,.13,wall)
    part(0,i*(d/2+.15),z+1.03,w-1,.42,.17,stone)
   part(i*(w/2+.03),0,z+.8,.16,d*.61,2.31,glass)
   part(0,i*(d/2+.2),z+.32,w+.65,.63,.42,wall)
   if detail:part(0,i*(d/2+.12),z+2.71,w-1,.15,.092,wall)
  n=max(4,round(w/3.55))
  for k in range(n+1):
   part((k/n-.5)*(w-1),i*(d/2+.19),.2,.48 if k%3 else 1.08,.64,H,wall)
   if k!=n and detail:
    u=((k+.5)/n-.5)*(w-1)
    part(u,i*(d/2+.11),.35,.115,.19,H-.4,wall)
    if (k+int(x))%5==0:
     part(u,i*(d/2+.31),.35,2.72,.64,H-.4,peach if facade!=wall else tan)
     part(u,i*(d/2+.66),1.05,1.11,.13,H-2.1,glass)
     for j in range(1,floors):part(u,i*(d/2+.71),j*3.86-.62,1.6,.22,1.45,wall)
    if k%4==0:
     for j in range(floors):part(u-.82,i*(d/2+.66),1.02+j*3.86,.84,.46,.57,stone)
  for j in [-.25,0,.25]:part(i*(w/2+.17),j*d,.18,.35,.54,H,wall)
  part(0,i*(d/2+.32),.1,4.5,.6,3.6,black)
  part(0,i*(d/2+1.3),3.69,6.9,3,.35,wall)
 if detail and int(x)%3:
  for j in [-1,1]:
   part(1,j*(d/2+.52),0,8,1.4,H+.51,tan)
   part(1,j*(d/2+1.27),.5,6,.21,H-.65,glass)
   for k in range(4):part(-2+2*k,j*(d/2+1.53),0,.27,.45,H,wall)
   for k in range(floors):part(1,j*(d/2+1.56),k*3.86,7,.42,.23,wall)
   part(1,j*(d/2+2.35),4.2,9.6,5,.48,wall)
   for b in [-2.8,4.8]:part(b,j*(d/2+3.83),0,.51,.51,4.2,tan)
 part(0,0,H,w+1.3,d+1.2,.63,wall)
 if flat:
  part(0,0,H+.64,w-.8,d-.9,.15,roof);part(-.23*w,0,H+.7,w*.26,d*.63,2.8,stone)
 else:
  z=H+.64;L=w*.5+.86;D=d*.5+.85;q=min(D,L*.7);T=z+min(q*.39,4.5)
  for s in [-1,1]:
   face([P(-L,s*D,z),P(L,s*D,z),P(L-q,0,T),P(-L+q,0,T)][::(-s)],roof)
   face([P(L*s,-D,z),P(L*s,D,z),P((L-q)*s,0,T)][::s],roof)
 finish('楼宇 %d · %d'%(x,y))
for a in [(977,1206,109,21,6,.14),(973,1168,83,19,6,0),(947,1189,20,30,6),(977,1104,93,20,5,-.16),(963,1074,72,21,5,-.22),(854,1133,75,22,5,-.58),(866,1175,63,18,6,-.44),(1141,1070,82,24,5,0),(1135,1121,74,21,5,.06),(1289,1075,105,22,6,.36),(1256,1125,95,19,5,.32),(1220,1191,107,25,5,.49),(819,955,70,18,6,1.6),(865,866,80,18,6,.5),(888,827,84,22,6,.53),(800,1280-140,18,19,3),(636,880,80,25,6,.55),(1033,724,98,20,6),(1071,762,136,24,6),(955,732,76,19,5),(823,619,118,32,3),(1087,539,83,24,6,-.23),(1091,497,82,23,6,-.23),(613,788,95,22,6,.62),(750,694,81,28,4)]:
 if a[0]==800:continue
 building(*a,facade=random.choice([peach,tan,wall]))
for j in range(3):building(980+j*4,1367+36*j,88,22,5,0,wall,True)
building(1143,1036,72,21,4,0,wall,True)
for x,y,a,n in [(609,486,.21,4),(699,489,.23,4),(548,301,.02,3),(640,302,.3,3),(727,324,.32,2),(944,293,.21,2),(1025,266,.2,3),(1121,388,-.33,3),(270,912,.38,6),(173,1030,.27,4),(219,1295,-.27,6),(122,1361,-.22,5),(555,1370,.55,6),(639,1381,.37,4),(458,1555,.62,3),(306,1615,-.42,4),(1498,498,-.38,6),(1598,317,.2,6),(1695,367,.34,5)]:
 for i in range(n):building(x-i*12*sin(a),y+34*i,68,18,6,a,random.choice([wall,tan,peach]),False,False)

group('04  花江图书馆 · 三翼与门厅')
def sign(text,xyz,width,mat=red,font='STXINGKA.TTF',az=0,depth=.018):
 ft=bpy.data.curves.new('建筑题字','FONT');ft.body=text;ft.align_x='CENTER';ft.align_y='CENTER'
 ft.font=bpy.data.fonts.load('C:/Windows/Fonts/'+font)
 ft.extrude=depth;ft.bevel_depth=.0008
 ob=bpy.data.objects.new(text,ft);C.objects.link(ob);bpy.context.view_layer.update()
 scale=width/ob.dimensions.x
 if len(text)==1 and mat==metal:scale=min(scale,.679/ob.dimensions.y)
 ob.scale=(scale,)*3;ob.rotation_euler=(pi/2,0,az);ob.location=xyz
 for m in mats:ob.data.materials.append(m)
 bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH')
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.select_set(False)
 ob.data.polygons.foreach_set('material_index',np.full(len(ob.data.polygons),mat,np.int32))
# Local facade coordinates. East entrance looks out to Zhengde Road.
cx,cy=981,911
def loc(u,d):return cx+d,cy-u
def block(u,d,z,w,b,h,m):
 box(*loc(u,d),z,b,w,h,m)
def rod(u,d,z,r,h,m,k=12):post(*loc(u,d),z,r,h,m,k)
def band(p,q,z,th,h,m):strip(loc(*p),loc(*q),z,th,h,m)
def outline(r):
 out=[]
 for u,d,lo,hi in [(39,18,-32.6,90),(-39,18,90,212.6),(0,-43,212.6,327.4)]:
  for a in np.linspace(lo,hi,39):
   b=math.radians(a);out.append((u+r*cos(b),d+r*sin(b)))
 return out
def rim(r,z,h,mat):
 a=outline(r)
 for i,p in enumerate(a):
  q=a[i-1];face([(*loc(*q),z),(*loc(*p),z),(*loc(*p),z+h),(*loc(*q),z+h)],mat)
 face([(*loc(*p),z+h) for p in a],mat)
rim(26.6,-.26,.42,paver)
# Repeated bands wrap three long faces, separated by open terraces.
for level,(z,H,rad) in enumerate([(0,8.8,18.1),(8.8,6.15,21),(14.95,5.25,18.4),(20.2,5.28,21.65)]):
 pts=outline(rad)
 for idx,P in enumerate(pts):
  Q=pts[idx-1];front=idx==39
  N=round(math.dist(P,Q)/1.07)
  for j in range(N):
   def pt(t,o=0):
    u=Q[0]+(P[0]-Q[0])*t/N;d=Q[1]+(P[1]-Q[1])*t/N
    if front:d+=1.2*(1-(u/39)**2)
    return (u,d+o)
   l,h=pt(j),pt(j+1);u,d=pt(j+.5)
   if front and level==0 and abs(u)<15.7:continue
   if front and level==2 and abs(u)<21:continue
   recessed=(level==2 and (idx in range(5,27) or idx in range(80,107))) or (level==3 and 46<idx<65)
   band(l,h,z,.96,.85,pale)
   band(l,h,z+H-1.01,1.08,1.04,pale)
   if recessed:
    band(l,h,z+.85,.09,.39,alloy)
    if j%5==0 and idx%5==0:rod(u,d,z,.32,H,concrete)
    continue
   band(l,h,z+.84,.26,H-1.75,libglass)
   band(l,h,z+H*.50,.43,.147,alloy)
   if level==0 and idx%4 and idx not in (0,39,78):
    band(l,h,z,.52,H,brick)
   else:
    # vertical sunshades
    vx,vy=h[0]-l[0],h[1]-l[1]
    box(*loc(*l),z+.64,.19,.82,H-1.29,pale,atan2(-vx,vy))
   if level==0:
    band(l,h,4.56,.65,.45,concrete)
  if not front or level!=0:
   face([(*loc(*Q),z+.15),(*loc(*P),z+.15),(*loc(P[0]*.68,P[1]*.68),z+.15),(*loc(Q[0]*.68,Q[1]*.68),z+.15)],concrete)
# Inner walls, stair cores, openings to upper roof
rim(10.9,.22,25.14,concrete)
for z,rad in [(8.8,21),(14.95,21),(20.2,21.65),(25.46,21.65)]:
 pts=outline(rad)
 face([(*loc(*p),z) for p in pts],slab)
 for j,p in enumerate(pts):band(pts[j-1],p,z,.64,.13,pale)
for k in range(3):
 a=pi/6+2*pi*k/3;u,d=43*cos(a),43*sin(a)
 rod(u,d,25.5,10.4,1.36,libglass,64)
 for j in range(48):rod(u+10.46*cos(j*pi/24),d+10.46*sin(j*pi/24),25.5,.095,1.46,alloy,6)
 for j in range(4):block(u-4+j*2.8,d,26.85,2.1,3.5,.94,roof)
 for z1 in [26.97,27.38]:
  for j in range(48):
   a=j*pi/24;b=a+pi/24
   band((u+10.4*cos(a),d+10.4*sin(a)),(u+10.4*cos(b),d+10.4*sin(b)),z1,.18,.152,alloy)
for d,a,b in [(-8,-37,37),(10,-43,43)]:
 for u in range(a,b+1,7):
  if abs(u)>27:
   block(u,d,25.55,3,3.69,.89,concrete)
   for n in range(2):rod(u,d+1.61*n-.89,26.44,.629,.104,roof)
for rr in (20.99,18.21):
 ps=outline(rr)
 for j in range(len(ps)):
  for z in (25.77,26.12):band(ps[j-1],ps[j],z,.095,.134,alloy)
  rod(*ps[j],25.38,.06,.85,pale)
for a in range(-8,9):
 block(a*1.44,43.88,.156,.02,6,.052,concrete)

for r,z,m in [(26,25.55,concrete),(24.8,25.92,pale),(24.3,26.04,libglass)]:
 a=outline(16)
 tri=[(u*r/60,d*r/60) for u,d in a]
 face([(*loc(*p),z) for p in tri],m)
 for j,p in enumerate(tri):
  band(tri[j-1],p,z-.42,.35,.45,m)
  if m==libglass and j%4==0:band((0,0),p,z+.02,.19,.18,alloy)
for j in range(-22,23):
 w=max(.5,min(20,(22-j)*.67+4))
 block(j,w*.02,26.065,.067,w,.09,alloy)
finish('大跨度三翼馆舍 · 层间露台和玻璃天窗')
# Recessed glazed lobby flanked by two rounded masonry walls
for s in [-1,1]:
 rod(s*14.98,33.15,.17,4.91,8.66,brick,64)
 rod(s*14.98,33.15,4.84,4.961,1.06,concrete,64)
 rod(s*16,33.06,14.93,4.31,5.31,brick,48)
 for j in range(5):block(s*(16.21+j*.68),37.96-j*.21,1.52,.36,.16,2.92,libglass)
block(0,35.12,8.42,32,11.46,.53,pale)
for i in range(-10,11):block(i*1.33,35.36,8.407,.018,9,.017,stone)
for i in range(-4,5):
 for d in [32.4,35.2,38.12]:rod(i*2.34,d,8.38,.103,.04,black)
block(0,31.4,1.38,23,.26,7.13,lobby)
for i in range(-11,12):
 block(i*.964,31.606,1.38,.07,.17,7.13,alloy)
for z in [1.4,3.95,5.55,7.12,8.32]:block(0,31.6,z,22.85,.13,.075,alloy)
block(0,31.95,1.34,15.6,.35,2.74,black)
for x in (-5,0,5):
 block(x,32.16,1.39,4.79,.17,2.4,lobby)
 for dx in [-2.32,-1.18,0,1.18,2.32]:block(x+dx,32.31,1.37,.054,.12,2.41,alloy)
 for dx in [-.18,.18]:block(x+dx,32.397,2.05,.03,.04,.61,white)
 for z in [1.42,2.27,3.73]:block(x,32.33,z,4.64,.05,.046,alloy)
 block(x,32.29,3.82,4.77,.36,.225,alloy)
for s in [-1,1]:
 block(s*7.85,32.02,1.35,.22,.45,2.8,black)
 block(s*8.74,32.19,1.37,1.31,.13,2.07,ivory)
 block(s*8.74,32.27,3.12,1.3,.03,.24,blue)
 for i in range(8):block(s*8.74,32.266,2.98-i*.14,.95,.02,.026,stone)
block(0,35.8,.1,25.2,8.08,1.30,slab)
for i in range(9):
 block(0,40.12+i*.45,.08,26.7+i*.06,.46,1.315-.139*i,stairs)
 block(0,40.335+i*.45,1.376-.139*i,26.7+i*.06,.036,.024,pale)
for s in [-1,1]:
 for i in range(10):block(s*13.78,39.89+i*.45,.11,.58,.46,1.64-.14*i,pale)
block(0,48,.012,38,8,.17,paver)
# Main sign at the lintel and curved enclosure above it
block(0,40.36,8.71,28,1.40,1.12,pale)
for j in range(-15,16):block(j*.91,40.466,9.85,.172,.49,4.12,alloy)
block(0,39.3,14.07,29,1.07,.85,pale)
for j in range(-12,13):block(j*.92,32.92,14.95,.083,.21,5.34,alloy)
block(0,32.78,14.94,27,.12,5.31,libglass)
finish('东侧门厅 · 铝框玻璃门、圆弧砖墙与花岗岩台阶')
sign('图 书 馆',(cx+41.17,-cy,11.97),12.18,metal,'STXINGKA.TTF',pi/2,.031)
sign('L I B R A R Y',(cx+41.126,-cy,9.28),6.74,metal,'arialbd.ttf',pi/2,.021)


group('05  湖畔亭桥')
def pavilion(x,y):
 post(x,y,-.1,11.4,.49,grass,32);post(x,y,.4,5.12,.6,stone,6)
 def xy(i,r,z):return (x+r*cos(i*pi/3),y+r*sin(i*pi/3),z)
 for i in range(6):
  post(*xy(i,3.75,1),.245,5.05,red,12)
  post(*xy(i,3.75,1),.33,.31,stone)
  for z in [4.8,5.24,5.68]:strip(xy(i,3.75,z)[:2],xy(i+1,3.75,z)[:2],z,.39,.33,red if z<5.5 else black)
  if i%3!=0:
   for z in [1.42,2.1]:strip(xy(i,3.76,z)[:2],xy(i+1,3.76,z)[:2],z,.21,.19,red)
  def tile(u,b):
   r=5.6*(1-b)+.14*b
   A=xy(i,r,0);B=xy(i+1,r,0)
   return (A[0]*(1-u)+B[0]*u,A[1]*(1-u)+B[1]*u,5.78+b*1.2+2.3*b**2+1.05*(2*u-1)**6*(1-b)**2)
  for j in range(20):
   for k in range(10):
    a=j/20;b=k/10
    face([tile(a,b),tile(a+.05,b),tile(a+.05,b+.1),tile(a,b+.1)],black if j in [0,19] else roof)
   p,q=tile(j/20,0),tile((j+1)/20,0)
   face([(*p[:2],p[2]-.29),(*q[:2],q[2]-.29),q,p],black)
 post(x,y,9,.38,1.3,black);post(x,y,10.3,.17,.65,gold)
 finish('湖岸六角亭')
def bridge(x,y,l,a):
 def P(s,k):return (x+s*cos(a)-k*sin(a),y+s*sin(a)+k*cos(a))
 box(x,y,1,l,4.4,.43,stone,a)
 for s in [-1,1]:
  for z in [1.67,2.38]:box(*P(0,s*2),z,l,.14,.14,wall,a)
  for i in range(round(l)+1):
   post(*P(i-l/2,s*2),1.39,.1,1.16,wall,4)
   if i%6==0:post(*P(i-l/2,s*1.55),-.21,.26,1.32,stone)
 finish('湖上步桥')
pavilion(805,884);pavilion(1118,893);pavilion(1107,950)
bridge(755,876,105,.17);bridge(1187,1101,71,-.02)
group('06  运动场')
def field(x,y,a=0):
 def P(i,j,z):return(x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a),z)
 def oval(r,z,m):
  pts=[P(s*r*cos(t*pi/48),s*(36+r*sin(t*pi/48)),z) for s in [1,-1] for t in range(49)]
  face(pts,m)
 oval(42,.1,track)
 for i in range(9):
  r=41.6-i*1.22
  def ring(R):return [P(s*R*cos(t*pi/48),s*(36+R*sin(t*pi/48)),.17) for s in [1,-1] for t in range(49)]
  p1,p2=ring(r),ring(r-.197)
  for l in range(98):face([p1[l-1],p1[l],p2[l],p2[l-1]],white)
 oval(31.65,.19,pitch)
 for k in range(14):box(*P(0,-48.75+k*7.5,.19),60,7.5,.03,pitch,a)
 for i in [-1,1]:
  box(*P(29*i,0,.23),.21,103,.04,white,a)
  for j in [-1,1]:box(*P(j*18,44*i,.23),.18,15,.04,white,a)
  box(*P(0,36.5*i,.23),36,.19,.04,white,a)
  for j in [-1,1]:post(*P(j*3.65,i*51.5,.24),.107,2.43,white)
  box(*P(0,i*51.5,2.6),7.5,.17,.15,white,a)
 for j in [-51.5,0,51.5]:box(*P(0,j,.23),58,.21,.04,white,a)
 for k in range(36):
  strip(P(9*cos(k*pi/18),9*sin(k*pi/18),0)[:2],P(9*cos((k+1)*pi/18),9*sin((k+1)*pi/18),0)[:2],.24,.18,.05,white)
 for s in [-1,1]:
  for k in range(7):box(*P((44+k)*s,0,0),1,74,.52+k*.45,stone,a)
  for j in [-54,54]:
   post(*P(46*s,j,0),.24,20,stone)
   box(*P(46*s,j,20),.35,4,2.35,roof,a)
   for u in range(6):
    for h in range(3):box(*P(46*s-.22*s,j-1.6+.63*u,20.15+h*.74),.23,.47,.51,white,a)
 finish('田径场')
field(615,985);field(910,488);field(873,1588,-.17)
# nested landscaped roads and groves
group('07  绿化')
def treebase(k):
 post(0,0,0,.155,4.7,bark,6);post(0,0,0,.165,1,wall,6)
 for j in range(13):
  a=j*2.4;z=rng(3.7,6.4);r=(7.9-z)*rng(.21,.59)
  X,Y=r*cos(a),r*sin(a);h=rng(1.3,1.86);w=rng(1.05,1.58)
  for i in range(4):
   aa=pi*.5*i;bb=aa+pi*.5
   face([(.12*cos(aa),.12*sin(aa),2.2),(.12*cos(bb),.12*sin(bb),2.2),(X,Y,z)],bark)
  last=None
  for l in range(5):
   b=-pi*.5+pi*l*.25
   curr=[]
   for m in range(6):
    angle=m*pi/3+.32*l
    rad=w*cos(b)*rng(.8,1.3)
    curr.append((X+rad*cos(angle),Y+rad*sin(angle),z+h*sin(b)+rng(-.2,.2)))
   if last:
    for m in range(6):face([last[m-1],last[m],curr[m],curr[m-1]],leaf[k])
   last=curr
 # Small sprays of leaves at outer branches
 for j in range(135):
  a=j*2.4;z=rng(3.25,7.2);r=(7.96-z)**.42*rng(1.21,1.99)
  x,y=r*cos(a),r*sin(a)
  for e in [0,1]:
   u=a+1.57*e;w=rng(.4,.97)
   face([(x-w*cos(u),y-w*sin(u),z-.26),(x+.31*cos(u+.95),y+.31*sin(u+.95),z-.78),(x+w*cos(u),y+w*sin(u),z+.34),(x,y,z+.79)],leaf[k])
 obj=finish('乔木'+str(k));return obj
bases=[treebase(k) for k in range(7)]
inst=[[] for _ in bases]
def tree(x,y,s=1,k=None):
 if k==None:k=random.choice([0,0,1,2,2,3,3,4,6])
 a=rng(0,6.28);s*=rng(.76,1.26)
 inst[k].append((x,-y,s,a))
for x in [1044,1059,1077,1092]:
 for y in range(844,1705,8):
  if 892<y<931 or 986<y<1033 or 1215<y<1303 or 1312<y<1340 or 1443<y<1464:continue
  if x in [1059,1077]:continue
  tree(x,y,1.24,random.choice([0,1,2,3,4]))
for i in range(134):
 t=i*pi*2/134;tree(958+106*cos(t),1261+56*sin(t),1.04,random.choice([0,3,4,4,5,6])) if abs(cos(t))<.79 and (sin(t)>.12 or sin(t)<-.85) and 925<958+106*cos(t)<1039 else None
for x in range(918,1040,6):tree(x,1224+sin(x*.14)*1.1,1.18,random.choice([1,2,4,4,5,6]))
for x in range(403,992,8):tree(x,1112-(x-403)*.138,1)
for x in range(0,100,6):tree(806+x*.80,924-x,1.15)
for i in range(108):
 x,y=random.choice([(rng(918,1032),rng(975,999)),(rng(1099,1120),rng(850,978)),(rng(830,866),rng(906,994)),(rng(1294,1347),rng(703,901))])
 if min(math.hypot(x-a,y-b) for a,b in [(1118,893),(1107,950)])>15:tree(x,y,1)
for x in [557,664,854,969]:
 for i in range(30):tree(x,(905 if x<700 else 406)+i*5.8,1)
for x,y,w,h,n in [(476,467,190,180,317),(558,1206,127,117,142),(1249,654,60,85,71),(1328,1131,75,190,138),(734,1550,82,145,134),(1246,1450,140,157,232),(600,330,250,44,108),(1020,370,200,84,94),(633,675,80,71,86),(820,1024,41,26,50),(688,931,8,94,62),(1232,919,11,128,82),(742,739,55,31,54),(865,638,60,43,60),(1166,1414,49,46,34),(594,1573,66,114,76),(983,1457,56,14,26),(902,1184,11,28,20),(1016,1046,17,28,28),(1116,984,20,10,17),(1080,237,380,100,233),(737,1756,275,50,173)]:
 for i in range(n):tree(rng(x-w,x+w),rng(y-h,y+h),rng(.8,1.6))
for x,y in [(805,884),(1107,950),(1118,893)]:
 for i in range(32):
  a=i*pi/16;tree(x+7*cos(a),y+7*sin(a),.24,3)
for i in range(90):
 x=rng(880,1035);y=rng(1227,1231);tree(x,y,rng(.21,.43),random.choice([0,1,3,4]))
for x,y,rx,ry,n in [(970,1178,48,9,42),(932,1048,53,12,61),(932,967,16,20,31),(1018,850,15,24,30),(952,815,71,17,32),(750,707,31,28,39),(665,835,29,33,41),(697,712,58,26,60),(723,1143,109,84,72),(1130,1275,34,57,50),(864,1254,28,18,31),(910,1304,62,8,31),(853,768,83,16,55),(790,569,44,42,73),(642,1079,62,10,39),(890,1040,23,52,75),(921,1113,4,66,64),(1050,582,69,61,71),(1180,684,48,102,143),(1400,558,64,41,60),(899,690,35,38,66),(1012,626,50,124,55),(1250,775,26,141,68),(1248,1367,103,44,82),(920,547,174,113,91)]:
 if x in [723,920]:continue
 for i in range(n):
  X=rng(x-rx,x+rx);Y=rng(y-ry,y+ry)
  if 1041<X<1095 or 1098<X<1207 and 812<Y<1248 or 905<X<1060 and 1230<Y<1289:continue
  tree(X,Y,rng(.68,1.63),random.choice([0,1,2,3,3,4]))
for x in (1066,1070):
 for y in range(851,1610,3):
  if 970<y<1047 or 1160<y<1353:continue
  tree(x,y,.24,random.choice([0,2,3]))
for x in [1045,1091]:
 for y in range(858,1548,3):
  if 976<y<1040 or 1215<y<1355:continue
  tree(x,y,.41,2)
for j in range(57):
 x=rng(575,1523);y=rng(31,221)
 if x<790 or x>1220 or y<143:
  building(x,y,rng(35,87),20,random.randint(5,9),rng(-.19,.19),random.choice([peach,wall,tan]),True,False)
group('07  绿化')
for j in range(650):
 x=rng(340,1600);y=rng(167,700)
 if x<490 or x>1130 and x<1240 or y<225:tree(x,y,rng(1.45,2.3),random.choice([0,2,3]))
for j in range(122):
 x=rng(720,873);y=rng(809,844)
 if x<754 or 828<x<846:tree(x,795+rng(-12,11),rng(1.01,1.6),random.choice([0,1,2,3]))
for j in range(58):
 tree(rng(974,1028),rng(976,988),rng(.25,.42),random.choice([1,2,3,4]))
# Special landscape, courtyards and academic interiors
group('09  科技楼与师生情广场')
def facade_tower(x,y,w,d,floors):
 H=floors*3.98
 box(x,y,-.14,w,d,H,glass)
 for s in [-1,1]:
  for k in range(floors):
   z=k*3.98
   box(x,y+s*(d/2+.1),z,w,.23,1.2,roof)
   box(x+s*(w/2+.1),y,z,.23,d,1.05,stone)
   box(x,y+s*(d/2+.1),z+3.08,w,.3,.11,wall)
   box(x+s*(w/2+.1),y,z+3.08,.31,d,.13,wall)
  for i in range(11):
   box(x+w*(i/10-.5),y+s*(d/2+.22),0,1.02,1.2,H+1,wall)
   if i<10:box(x+w*((i+.5)/10-.5),y+s*(d/2+.19),0,.12,.29,H,stone)
  for i in range(7):box(x+s*(w/2+.21),y+d*(i/6-.5),0,1.2,1,H+.84,wall)
 box(x,y,H-.28,w+1.8,d+1.9,1.27,wall)
 box(x,y,H+1,w-2,d-2,.5,roof)
 box(x+5,y,H+1,12,d*.53,2.8,stone)
 finish('科技楼 · 竖向窗格')
facade_tower(1125,1576,33,25,14)
facade_tower(1156,1580,30,23,6)
box(1138,1544,0,74,29,18.1,wall)
box(1138,1529,0,57,1.5,16.2,glass)
box(1100,1544,.01,2.5,27,17,wall)
box(1098,1544,1,2.2,21,15,glass)
for k in range(17):
 box(1110+k*3.5,1528.15,0,.16,.24,16.2,black)
 if k>5:box(1110+k*3.5,1527,0,1.5,2.3,11.1,wall)
box(1149,1527,10.6,40,3,1.15,wall)
for h in (4,7.7,11.5):box(1138,1528.1,h,57,.2,.16,roof)
box(1138,1544,18.1,73,27,.18,roof)
finish('科技楼 · 裙楼')
for j in range(9):
 for i in range(48):
  def amph(a,r):
   a=a/48*2.46-1.23
   return 1124+r*sin(a),1393+r*cos(a)
  strip(amph(i,26+j*.94),amph(i+1,26+j*.94),-.05,.96,.25+.28*j,stone)
post(1124,1393,-.1,25.98,.21,stone,70)
for j in range(4):
 for i in range(64):
  t=2*pi*i/64
  strip((1124+(12+j*3)*cos(t),1393+(12+j*3)*sin(t)),(1124+(12+j*3)*cos(t+pi/32),1393+(12+j*3)*sin(t+pi/32)),.114,.15,.018,peach)
finish('师生情广场 · 弧形台阶')
for i in range(32):
 tree(1094+i*2.5,1518+sin(i)*3,rng(.44,.78),random.choice([0,2,3]))
for i in range(13):tree(1097+i*6,1465+8*sin(i/3),.91,3)
group('10  校训石与正德路')
post(1068,1176,.33,4.7,.29,stone,60)
for i in range(60):
 a=i*pi/30;tree(1068+4.4*cos(a),1176+4.4*sin(a),.116,1)
def boulder():
 layers=[(.56,3.76,1.1),(.93,3.89,1.31),(2.6,3.67,1.2),(3.47,3.01,.91),(3.67,2.19,.39)]
 prev=None
 for j,(z,w,d) in enumerate(layers):
  ring=[(1068+w*x+rng(-.12,.12),1176+d*y+rng(-.073,.07),z+rng(-.17,.17)) for x,y in [(-1,-.33),(-.76,-1),(.36,-1),(.89,-.72),(1,.32),(.82,.91),(.52,1),(-.57,1),(-.91,.74)]]
  if prev:
   for i in range(len(ring)):face([prev[i-1],prev[i],ring[i],ring[i-1]],granite)
  prev=ring
 face(ring,granite)
boulder()
finish('校训石 · 基座及景石')
sign('正德厚学  笃行致新',(1068,-1177.427,1.95),6.01)
for y in [1165,1187,1210]:
 for x in [1050,1086]:
  post(x,y,.16,.107,6.6,black);box(x,y,6.62,2,.13,.16,black)
  for s in [-1,1]:
   box(x+.92*s,y,6.57,.69,.24,.11,bulb)
finish('校训石 · 街灯')
# Library and classrooms are separate full scale sets outside the campus footprint
def desk(x,y,w,d,mat):
 box(x,y,.747,w,d,.06,mat)
 for s in [-1,1]:
  for q in [-1,1]:box(x+s*(w*.5-.09),y+q*(d*.5-.08),.02,.047,.047,.73,black)
def chair(x,y,s):
 box(x,y,.435,.47,.45,.058,oak)
 box(x,y+s*.23,.59,.474,.043,.29,oak)
 for i in (-1,1):
  for j in (-1,1):box(x+i*.187,y+j*.185,.015,.031,.031,.435,black)
  box(x+i*.187,y+s*.213,.42,.028,.029,.44,black)
def room(x,w,d,H):
 box(x,0,-.24,w,d,.24,ivory)
 for u in np.arange(-w*.5,w*.5,1.2):box(x+u,0,.001,.007,d,.002,tan)
 for y in np.arange(-d*.5,d*.5,1.2):box(x,y,.001,w,.007,.002,tan)
 box(x,0,H,w,d,.16,wall)
 for s in (-1,1):
  box(x,s*d/2,0,w,.18,H,ivory);box(x,s*(d/2-.136),0,w,.11,.12,stone)
 box(x-w/2,0,0,.2,d,H,ivory)
 for i in np.arange(-d/2,d/2,1.28):
  box(x+w/2,i,0,.23,.09,H,black)
  box(x+w/2+.2,i+.64,0,.05,1.3,H,day)
 for z in [.85,3.1]:box(x+w/2,0,z,.18,d,.072,black)
 for i in [-1,0,1]:
  for j in range(-2,3):
   box(x+i*w*.29,j*2.58,H-.08,2.29,.37,.085,wall)
   box(x+i*w*.29,j*2.58,H-.087,2.16,.29,.009,bulb)
 for i in [-4.1,0,4.1]:box(x,i,H-.29,w,.31,.3,wall)
def books(x,y,z,w):
 u=0
 while u<w-.072:
  bw=rng(.022,.071);h=rng(.19,.305)
  box(x+u+bw/2,y,z,bw,.205,h,random.choice(vols))
  box(x+u+bw/2,y+.105,z+.031,bw*.94,.005,.023,ivory)
  if random.random()<.49:box(x+u+bw/2,y+.105,z+h*.75,bw*.73,.004,.006,gold)
  u+=bw+.0035
group('11  花江图书馆 · 阅读空间')
X=-5000
room(X,13,14,3.78)
def shelf(x,y,n,l):
 for j in range(n):
  a=x+j*1.16
  box(a+.58,y-.18,.05,1.16,.042,l*.332+.12,honey)
  for k in range(l):
   box(a+.58,y,.095+k*.332,1.16,.43,.036,honey)
   books(a+.035,y+.061,.131+k*.332,1.10)
  for xx in [a,a+1.16]:box(xx,y,0,.037,.465,.14+.332*l,honey)
  box(a+.58,y,.095+l*.332,1.18,.5,.081,honey)
  box(a+.58,y,0,1.16,.43,.092,honey)
shelf(X-6.33,-6.55,6,7)
shelf(X-6.33,-2.3,2,3)
shelf(X-1.23,-4.33,2,3)
shelf(X+2.45,-.89,3,3)
shelf(X+.77,-5.52,1,3)
for x in [X+1.40,X+4.74]:
 box(x,-4.18,0,.47,.51,3.5,wall)
 for k in range(11):box(x-.218+.044*k,-3.91,0,.028,.049,3.28,oak)
 box(x,-3.865,.14,.47,.071,.112,roof)
for x,text in [(X+1.40,'正德厚学'),(X+4.74,'笃行致新')]:
 for j,sym in enumerate(text):sign(sym,(x,3.844,2.43-j*.325),.245,ink,'simkai.ttf')
for k in range(26):box(X+1.42+k*.148,-5.39,3.06,.054,2.65,.19,oak)
box(X+2.97,-4.18,2.91,6.49,.63,.55,wall)
for u in [-1,1]:
 box(X+u*4.72,-1.92,3.38,.54,9.89,.4,ivory)
 box(X+u*4.4,-1.92,3.44,.097,9.71,.065,bulb)
box(X+3.15,-6.87,1.03,2.16,.062,1.82,day)
for j in range(4):box(X+2.1+j*.69,-6.776,.97,.044,.13,2.08,wall)
for offset,y in [(-3.56,-4.12),(.78,.87),(-3.45,1.27),(4.42,3.85)]:
 x=X+offset;desk(x,y,2.06,1.067,honey)
 for i in [-1,1]:
  for j in [-1,1]:
   a=x+i*.52;b=y+j*.731
   box(a,b,.455,.428,.43,.061,black)
   box(a,b+j*.228,.79,.455,.049,.062,honey)
   for k in [-1,1]:
    box(a+k*.192,b+j*.215,.008,.033,.034,.816,honey)
    box(a+k*.192,b-j*.172,.008,.034,.034,.45,honey)
    box(a+k*.19,b,.62,.03,.41,.03,honey)
 post(x,y,.806,.118,.182,peach,20)
 post(x,y,.976,.128,.032,bark,20)
 for j in range(27):
  a=j*2.4;w=rng(.125,.269);b=rng(1.052,1.29)
  tip=(x+w*cos(a),y+w*sin(a),b-.052)
  u=(x+.64*w*cos(a+.52),y+.64*w*sin(a+.52),b)
  v1=(x+.68*w*cos(a-.53),y+.68*w*sin(a-.53),b)
  center=(x+.66*w*cos(a),y+.66*w*sin(a),b+.016)
  face([(x,y,1.0),u,tip,center],green)
  face([(x,y,1.0),center,tip,v1],emerald)
finish('浅木书架与矮柜 · 格栅、桌椅及绿植')


group('12  教学楼 · 阶梯教室布景')
X=-5100;room(X,16,17,5.8)
box(X,-8.31,1.12,13.82,.14,3.48,oak);box(X,-8.17,1.23,13.6,.16,3.25,board)
box(X,-8.04,1.49,6.76,.1,3.4,black);box(X,-7.97,1.58,6.57,.06,3.2,ivory)
box(X,-6.44,0,15.8,4.1,.26,oak)
box(X-4.3,-5.88,.29,2,.81,1.13,bark);box(X-4.3,-5.88,1.41,2.1,1,.096,oak)
for i in range(10):
 y=-3.46+i*1.21;h=i*.145
 box(X,y,-.02,15.93,1.22,h+.04,stone)
 for start,count in [(-7.2,5),(-2.93,9),(4.16,5)]:
  x=X+start+.314*count
  box(x,y-.21,h+.77,.63*count,.425,.06,oak)
  box(x,y-.38,h+.24,.63*count,.04,.47,oak)
  for k in range(count):
   a=X+start+.63*k+.28
   box(a,y+.26,h+.435,.56,.47,.085,seat)
   box(a,y+.47,h+.52,.56,.076,.48,seat)
   box(a,y+.51,h+.79,.56,.038,.17,oak)
   for s in [-1,1]:box(a+s*.23,y+.21,h,.064,.095,.46,black)
   box(a,y-.25,h,.12,.083,.76,black)
finish('阶梯座位和黑板')
sign('桂林电子科技大学',(X,7.92,3.49),4.81)
sign('正德厚学  笃行致新',(X,7.92,2.51),3.85)
group('13  电子信息 · 实验台布景')
X=-5200;room(X,12,13,4.1)
for x in [X-3.63,X,X+3.63]:
 for y in [-4.5,-1,2.5]:
  desk(x,y,2.97,1.35,stone)
  box(x,y,.817,2.86,1.29,.04,board)
  for s in [-1,1]:
   box(x+s*1.33,y-.4,.79,.06,.07,1.34,roof)
   box(x+s*.91,y-.23,.84,.56,.53,.5,ivory)
   box(x+s*.91,y+.044,1.01,.46,.016,.246,black)
   box(x+s*.91,y+.053,1.064,.34,.014,.101,led)
   for i in range(4):box(x+s*.91-.137+i*.096,y+.06,.89,.061,.05,.066,red if i%2 else black)
  box(x,y-.37,2.13,2.89,.46,.054,wall)
  box(x,y-.37,2.08,2.74,.11,.04,bulb)
  box(x,y-.14,.84,1.1,.42,.72,wall)
  box(x-.125,y+.08,.9,.762,.032,.565,black)
  box(x-.125,y+.098,.922,.71,.01,.51,display)
  for j in range(4):
   for k in range(3):
    xx=x+.321+k*.082
    box(xx,y+.095,1.005+j*.12,.052,.06,.055,roof)
    box(xx,y+.128,1.03+j*.12,.011,.01,.029,ivory)
  for j in range(3):box(x+.31+j*.09,y+.106,1.482,.06,.04,.035,gold)
  box(x,y+.416,.841,.764,.412,.027,pcb)
  for a in [-1,1]:
   for b in [-1,1]:
    box(x+.325*a,y+.416+.15*b,.865,.04,.04,.015,gold)
  for j in range(23):
   box(x-.31+j*.028,y+.415,.87,.004,.253,.003,gold)
  for j in range(6):
   box(x-.26+j*.105,y+.518,.876,.064,.053,.041,black)
  for j in range(17):box(x-.287+j*.034,y+.26,.864,.011,.022,.054,led if j%3==0 else gold)
  box(x,y+.382,.87,.177,.141,.036,black)
  for j in range(2):
   prev=None
   for i in range(48):
    t=i/47;p=(x+.78-.41*t,y+.123+.288*t+.096*sin(t*pi*2+j*.4),.89-.012*sin(t*6))
    if prev:strip(prev[:2],p[:2],.885+j*.016,.015,.012,red if j else black)
    prev=p
finish('示波器、电源、电路板和实验桌')
group('14  彩虹大道与篮球场')
for x in [497,523]:
 for y in [949,984,1019]:
  box(x,y,.01,23.62,34,.13,pitch)
  box(x,y,.151,15.6,28.4,.09,blue)
  for s in [-1,1]:
   box(x+s*7.6,y,.26,.11,28.16,.018,white)
   box(x,y+s*14,.26,15.2,.106,.018,white)
   box(x,y+s*11,.26,4.86,5.84,.022,track)
   post(x,y+s*14.58,.11,.136,3.76,black)
   box(x,y+s*13.25,2.92,1.88,.1,1.22,ivory)
   box(x,y+s*13.95,3.58,.13,1.5,.14,black)
   box(x,y+s*13.16,3.09,.64,.083,.41,red)
   box(x,y+s*13.10,3.14,.54,.079,.31,wall)
   for r,d,z in [(1.87,s*8,.284),(.23,s*12.96,3.11),(6.44,s*12.6,.26)]:
    for k in range(40):
     a=k*pi/20;b=(k+1)*pi/20
     if abs(d+r*sin(a))>13.9:continue
     strip((x+r*cos(a),y+d+r*sin(a)),(x+r*cos(b),y+d+r*sin(b)),z,.084 if r>1 else .048,.024,white if r>1 else red)
  box(x,y,.264,15.24,.094,.026,white)
  for k in range(40):
   a=k*pi/20;b=(k+1)*pi/20
   strip((x+1.85*cos(a),y+1.85*sin(a)),(x+1.85*cos(b),y+1.85*sin(b)),.264,.083,.025,white)
for x in [480,540]:
 for y in range(927,1049,12):
  post(x,y,0,.14,9,black);box(x,y,9,.48,1.2,.19,bulb)
finish('花江篮球场')
# The blue/red bands on the campus diagram denote a route. Model the pavement from aerial photographs.
group('15  彩虹大道 · 环湖段')
def rd(y,k=0):
 d=max(0.,962-y)
 return (674+.002*d*d+k,y+.004*d*k)
def ribbon(y0,y1,u,w,z,m):
 for j in range(int(y0),int(y1),3):
  a,b=j,min(y1,j+3)
  face([(*rd(a,u-w/2),z),(*rd(a,u+w/2),z),(*rd(b,u+w/2),z),(*rd(b,u-w/2),z)],m)
for u,w,z,m in [(0,12,.16,asphalt),(0,.15,.187,gold),(-5.56,.12,.183,white),(5.56,.12,.183,white)]:
 ribbon(709,1064,u,w,z,m)
for side in [-1,1]:
 ribbon(712,1058,side*8.96,2.64,.18,trail)
 for s in [6.06,7.6,10.34]:ribbon(712,1058,side*s,.2,.24,concrete)
 ribbon(712,1058,side*6.84,1.49,.172,grass)
 for y in range(720,1042,9):
  if abs(y-854)<6 or abs(y-928)<6:continue
  tree(*rd(y,side*6.85),.87,random.choice([0,2,3,3,1]))
 for y in [735,788,840,904,966,1031]:
  for e in [-1,1]:
   for b in [-1,1]:strip(rd(y,side*2.85+.51*e),rd(y+b*1.65,side*2.85),.19,.106,.02,white)
for y in range(735,1042,27):
 x,b=rd(y,-7.25)
 post(x,b,.18,.078,7.67,alloy)
 for j in range(9):
  a=j*pi/18;t=(j+1)*pi/18
  strip((x+1.64*(1-cos(a)),b),(x+1.64*(1-cos(t)),b),7.8+1.47*sin(a),.11,.16,alloy)
 box(x+2.02,b,9.17,.92,.24,.13,bulb)
for y in (852,927,1035):
 for j in range(-6,7):strip(rd(y-1.86,j*.84),rd(y+1.86,j*.84),.195,.39,.02,white)
for j in range(760,1032,2):
 def shorewalk(y):
  return rd(y,15+2.6*sin(y*.041))
 strip(shorewalk(j),shorewalk(j+2),-.10,2.25,.201,trail)
for j in range(9):
 for i in range(52):
  def amph(t,r):
   angle=(t/52-.5)*pi*.99+.51
   return 677+cos(angle)*r,821+sin(angle)*r
  strip(amph(i,16+.8*j),amph(i+1,16+.8*j),0,.81,.22+j*.263,stairs)
post(677,821,-.11,16.2,.24,paver,76)
for rad in (6,10.5,14.4):
 for i in range(80):
  a=pi*i/40;b=a+pi/40
  strip((677+rad*cos(a),821+rad*sin(a)),(677+rad*cos(b),821+rad*sin(b)),.14,.149,.015,trail)
finish('沥青道路、标线、林下步道、滨水慢行道与弧形台阶')
for j in range(len(inst)):
 def keep(it):
  x,y=-it[1],it[0]
  if 714<x<1053 and abs(y-rd(x)[0])<6.41:return False
  if 674<y<705 and 799<x<842:return False
  if 915<y<1045 and abs(x-911)<19:return False
  if 914<y<1030 and 850<x<973 and (y-983)**2+(x-911)**2<55**2:return False
  return True
 inst[j]=[it for it in inst[j] if keep(it)]
for u in [-1,1]:
 for j in range(10):tree(1025+rng(-3,6),cy+u*(21+j*2.9),rng(.64,1.19),random.choice([3,0,2]))
 for t in range(16):tree(1028+t*.68,cy+u*16,.16,3)
for j in range(15):
 tree(923+rng(-5,4),865+6*j,.89,random.choice([0,1,2,3]))


group('16  花江校区南门 · 校名景石')
# Slanted natural stone as seen from Chaoyang Road
X,Y=1068,1714
box(X,Y+27,-.18,61,55,.28,asphalt)
box(X,Y+30,-.19,220,18,.34,asphalt)
for s in (-1,1):
 for y in range(1692,1742,7):box(X+s*10,y,.171,.155,3.15,.024,white)
 for x in [X+s*24,X+s*28]:
  for y in range(1630,1744,9):tree(x,y,rng(1.12,1.74),random.choice([0,1,3]))
 for x in [X+s*17,X+s*16.5]:box(x,1700,.09,.19,75,.25,stone)
 for i in range(12):
  post(X+s*(3.6+i*.84),1696,.14,.098,.76,alloy)
  post(X+s*(3.6+i*.84),1696,.72,.101,.13,red)
 box(X+s*7.8,1696,.98,9.3,.14,.165,white)
 for k in range(7):box(X+s*(3.7+k*1.37),1696,1,.65,.15,.13,red)
box(X,1693,.13,4.46,9,.34,concrete)
box(X,1693,.44,3.32,5.5,2.68,ivory)
box(X,1693,1.34,3.41,5.61,1.57,libglass)
box(X,1693,3.11,4.13,6.4,.32,roof)
for i in [-1,0,1]:box(X+i*1.56,1695.85,1.32,.056,.087,1.65,white)
post(X,Y,.15,5.08,.29,stairs,90);post(X,Y,.44,4.97,.105,grass,96)
# Faceted edge and inclined crown
A=[(-1.02,.32),(-.96,.93),(-.87,3.67),(-.89,6.47),(-.73,8.0),(-.41,8.22),(.21,8.47),(.768,8.94),(.913,8.68),(.94,6.02),(1.03,2.15),(1.09,.32)]
for d in [-.51,.51]:
 face([(X+x,Y+d,z) for x,z in A][::(1 if d>0 else -1)],monument)
for j in range(len(A)):
 a,h=A[j-1];b,k=A[j];face([(X+a,Y-.51,h),(X+a,Y+.51,h),(X+b,Y+.51,k),(X+b,Y-.51,k)],monument)
for side in [-1,1]:
 for q in range(2):
  a=X+side*(1.37+q*.91);b=Y-.62+q*.4
  lower=[(a+cos(t*pi/5)*.91,b+sin(t*pi/5)*.81,.36) for t in range(10)]
  upper=[(a+cos(t*pi/5)*.59+.16,b+sin(t*pi/5)*.56,1.41+.12*side+.36*sin(t*1.3)+.22*q) for t in range(10)]
  for j in range(10):
   face([lower[j-1],lower[j],upper[j],upper[j-1]],monument)
   face([upper[j-1],upper[j],(a+.19,b,1.93+.23*q)],monument)
finish('南门 · 竖式校名石碑与门岗')
for j,ch in enumerate('桂林电子科技大学'):
 sign(ch,(X+.04,Y*-1-.527,7.631-.806*j),.72,metal,'STXINGKA.TTF',0,.039)
for row in range(4):
 n=round(117-row*10)
 for j in range(n):
  a=j*pi*2/n;r0=4.75-row*.31
  xx=X+r0*cos(a);yy=Y+r0*sin(a)
  post(xx,yy,.52,.216,.185+.039*row,green,6)
  for k in range(5):
   px=xx+rng(-.162,.162);py=yy+rng(-.166,.166)
   post(px,py,.691+.039*row,rng(.049,.116),rng(.06,.135),random.choice([magenta,pink,magenta,rose] if row>0 else [emerald,green,green,red]),6)
for j in range(16):
 t=j*2*pi/16;xx=X+2.83*cos(t);yy=Y+2.18*sin(t)
 for i in range(36):
  a=i*2.4;L=rng(.43,1.18);h=1.05+.58*(1.18-L)
  tip=(xx+cos(a)*L,yy+sin(a)*L,h-.27)
  mid=(xx+.54*L*cos(a),yy+.54*L*sin(a),h)
  for s0 in [-1,1]:
   edge=(mid[0]+s0*.084*sin(a),mid[1]-s0*.084*cos(a),h-.081)
   face([(xx,yy,.59),mid,edge],emerald)
   face([mid,tip,edge],green if s0==1 else emerald)
finish('花带与苏铁')


for j in range(len(inst)):
 inst[j]=[z for z in inst[j] if not (1020<z[0]<1078 and abs(z[1]+911)<14.4)]
for k,base in enumerate(bases):
 for i,(x,y,s,a) in enumerate(inst[k]):
  ob=base if i==0 else bpy.data.objects.new('桂树',base.data)
  if i:C.objects.link(ob)
  ob.location=(x,y,0);ob.scale=(s,s,s);ob.rotation_euler.z=a
# GPU geometry uses the same Blender meshes and animated camera matrices
group('08  摄影机')
shots=[
 ('烟雨峰林',(747,980,4.2),(755,957,5.9),(778,827,12),(799,808,13),42),
 ('花江全景',(889,1542,133),(906,1434,99),(995,973,31),(987,898,26),39),
 ('正德路',(1068,1296,12),(1068,1150,6),(1068,970,19),(1068,919,13),37),
 ('思贤湖',(915,1369,34),(1007,1339,24),(978,1207,13),(968,1208,15),33),
 ('花江图书馆',(1059,1098,109),(1155,998,76),(980,911,9),(981,910,10),41),
 ('田径场',(506,1123,97),(545,1105,72),(618,981,5),(621,980,4),31),
 ('湖畔亭台',(731,953,4.8),(765,927,4),(800,877,6),(802,877,6),44),
 ('晚照花江',(1163,1327,63),(1134,1446,111),(994,1007,47),(970,1004,71),37)]
shots=[('花江校区南门',(1073.9,1743,4.36),(1067.43,1734.9,3.28),(1068,1714,4.22),(1068,1714,4.62),40),shots[1],
 ('科技楼与广场',(1087,1328,26),(1114,1351,31),(1107,1540,20),(1121,1552,23),37),
 ('正德路',(1068,1333,12),(1068,1216,8),(1068,991,17),(1068,917,11),39),
 ('校训石',(1062,1195,3.98),(1070,1191,2.99),(1068,1176,1.95),(1068,1176,1.97),47),
 shots[3],shots[4],
 ('图书馆正门',(1067,920,6.46),(1050.5,910.42,3.28),(1017,910,8.44),(1018,911,7.91),32),
 ('花江阅览室',(-5002.56,3.26,1.517),(-5001.55,2.86,1.395),(-4999.46,-4.58,1.46),(-4998.95,-4.75,1.42),23),
 ('阶梯教室',(-5102.4,6.5,3.51),(-5098.7,5.31,3.18),(-5100,-6.69,2.14),(-5100,-6.64,2.16),26),
 ('电子实验台',(-5200.76,1.06,1.625),(-5199.84,.435,1.418),(-5200,-.88,1.09),(-5200.07,-.81,1.108),32),
 shots[5],
 ('篮球场',(468,1027,24),(480,988,14),(516,979,1),(522,953,2),32),
 ('彩虹大道 · 俯瞰',(717,857,88),(738,833,69),(707,849,1),(720,819,2),32),
 ('彩虹大道 · 林荫',(675.92,1016,3.8),(676.23,943,2.7),(675.5,942,2.35),(687,891,3.3),29),
 shots[6],
 ('相思湖与鸿亭',(1188,956,8.2),(1160,968,5),(1104,946,8),(1105,947,6),46),
 shots[7]]
lengths=[96,120,96,96,96,120,120,120,120,96,96,96,96,96,96,120,120,120]
S.frame_start=1;S.frame_end=sum(lengths)
assert S.frame_end==1920
cameras=[]
for i,(name,st,en,p,q,lens) in enumerate(shots):
 F=lengths[i];start=sum(lengths[:i])
 cd=bpy.data.cameras.new(name);cd.lens=lens;cd.clip_end=5000;cd.clip_start=.04
 cam=bpy.data.objects.new('%02d  '%(i+1)+name,cd);C.objects.link(cam);cameras.append(cam)
 mark=S.timeline_markers.new(name,frame=start+1);mark.camera=cam
 for j in range(F):
  t=j/(F-1);t=.65*t+.35*t*t*(3-2*t)
  def interp(a,b):
   x,y,z=[u*(1-t)+w*t for u,w in zip(a,b)];return Vector((x,-y,z))
  pos=interp(st,en);target=interp(p,q)
  if i in [1,2,5,6,11,12,15,16,17]:
   dx,dy=en[0]-st[0],en[1]-st[1]
   pos+=Vector((dy,dx,0))*.103*sin(t*pi)
  cam.location=pos;cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler()
  cam.keyframe_insert('location',frame=start+j+1);cam.keyframe_insert('rotation_euler',frame=start+j+1)
S.camera=cameras[0];S.frame_set(1)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.clip_end=6000;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
S['说明']='桂林电子科技大学花江校区 · 依据校区示意图与花江校区照片进行的三维艺术重建，非精测模型。时间线含 18 个机位。'
S['校核范围']='南门、彩虹大道、图书馆外形、入口与阅读区参考照片，楼体尺寸及室内位置为推定。'
S['资料']='https://www.guet.edu.cn/hjxqdt/list.htm  https://www.guet.edu.cn/tsgd/list.htm'
sound=S.sequence_editor_create().strips.new_sound('J.S. Bach · Prelude BWV 846',str(R/'Bach-BWV846.wav'),1,1)
sound.sound.pack()
S.sync_mode='AUDIO_SYNC'
for ft in list(bpy.data.fonts):
 if not ft.users and ft.filepath:bpy.data.fonts.remove(ft)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R.parent/'outputs'/'桂电花江校区-实景校正版.blend'),compress=True)
def export(mesh):
 mesh.calc_loop_triangles()
 n=len(mesh.loop_triangles);p=np.empty(len(mesh.vertices)*3,np.float32)
 mesh.vertices.foreach_get('co',p)
 ix=np.empty(3*n,np.int32);mesh.loop_triangles.foreach_get('vertices',ix)
 ma=np.empty(n,np.int32);mesh.loop_triangles.foreach_get('material_index',ma)
 pts=p.reshape(-1,3)[ix].reshape(n,3,3)
 N=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),.0000001)
 col=np.array(codes,np.float32)[ma] if len(mesh.materials)==len(mats) else np.tile(np.array(codes[red],np.float32),(n,1))
 return np.hstack([pts.reshape(-1,3),np.repeat(np.hstack([N,col]),3,axis=0)])
allmeshes=[export(m) for m in bpy.data.meshes if not m.name.startswith('乔木')]
data={'mesh':np.vstack(allmeshes)}
for i,base in enumerate(bases):
 data['tree'+str(i)]=export(base.data);data['ins'+str(i)]=np.array(inst[i],np.float32)
camdata=[]
for idx,cam in enumerate(cameras):
 for j in range(lengths[idx]):
  S.frame_set(sum(lengths[:idx])+j+1)
  camdata.append([*cam.matrix_world.translation,*(-cam.matrix_world.col[2].xyz),cam.data.lens])
S.frame_set(1)
np.savez(R/'campus18.npz',**data,cams=np.array(camdata,np.float32),lengths=np.array(lengths))
print('SCENE COMPLETE',data['mesh'].shape,len(camdata))


