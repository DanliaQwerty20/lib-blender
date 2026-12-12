"""Original staging test. Run with bpy 5.2 or Blender --background --python."""
import bpy, math, random, time, os
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
out=Path(__file__).resolve().parent
random.seed(41)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv("SAMPLES",8))
sc.cycles.use_denoising=True
sc.cycles.max_bounces=5
sc.cycles.transparent_max_bounces=6
sc.render.resolution_x=int(os.getenv("WIDTH",432))
sc.render.resolution_y=sc.render.resolution_x*16//9
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new("Overcast")
sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.66,.78,.9,1)
sky.inputs[1].default_value=1.1
def material(name,col,r=.55,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*col,1)
 n.inputs['Roughness'].default_value=r;n.inputs['Metallic'].default_value=metal
 return m
def bump(m,scale,dist):
 t=m.node_tree
 noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
 noise.inputs['Detail'].default_value=3
 coord=t.nodes.new('ShaderNodeTexCoord')
 b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=dist
 t.links.new(coord.outputs['Object'],noise.inputs['Vector'])
 t.links.new(noise.outputs['Fac'],b.inputs['Height'])
 t.links.new(b.outputs['Normal'],t.nodes.get('Principled BSDF').inputs['Normal'])
boat=material('L1 | painted green',(.035,.106,.08),.34,.32)
edge=material('Worn metal',(.28,.31,.27),.34,.7)
black=material('Rubber',(.012,.017,.021))
water=material('Floodwater',(.095,.073,.037),.15,.18)
water.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.34
bump(water,3,.026);bump(boat,68,.001)
blue=material('Gate',(.03,.16,.32),.47)
cap=material('B1 | cap',(.006,.096,.68),.34)
pet=material('PET with water',(.46,.69,.74),.13)
p=pet.node_tree.nodes.get('Principled BSDF')
p.inputs['Transmission Weight'].default_value=.84;p.inputs['IOR'].default_value=1.36
wood=material('Oak',(.24,.119,.052))
white=material('Limestone',(.71,.64,.48))
dark=material('Window',(.019,.046,.054),.18,.35)
rust=material('Tiled roof',(.23,.067,.028))
slate=material('Slate',(.082,.097,.106))
rope=material('Hemp',(.46,.32,.16))
bark=material('Branches',(.054,.042,.026))
leaves=[material('Leaf',c) for c in [(.067,.098,.039),(.12,.145,.05),(.17,.18,.07)]]
def finish(o,m,name):
 o.name=name;o.data.materials.append(m);return o
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);return finish(o,m,name)
def bevel(o,b):
 if b:
  mod=o.modifiers.new('Edges','BEVEL');mod.width=b;mod.segments=2
 return o
def box(loc,size,m,b=0,a=0):
 x,y,z=loc;w,d,h=[q/2 for q in size]
 v=[(i*w,j*d,k*h) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=mesh(m.name,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
 o.location=loc;o.rotation_euler.x=a;return bevel(o,b)
def line(pts,r,m):
 d=bpy.data.curves.new('Profile','CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
 s=d.splines.new('POLY');s.points.add(len(pts)-1)
 for p,co in zip(s.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(m.name,d);sc.collection.objects.link(o);return finish(o,m,m.name)
def surf(x,y):return .012*sin(6*x+8*y)+.018*sin(3*y-1.6*x)+.006*cos(13*y+4*x)
n=180
v=[(x,y,surf(x,y)) for j in range(321) for i in range(n) for x,y in [((i-90)*.14,j*.14-5)]]
f=[(i,i+1,i+1+n,i+n) for i in range(320*n) if i%n<n-1]
sea=mesh('Water',v,f,water)
for poly in sea.data.polygons:poly.use_smooth=True
# Hull sides, rim, bench and mooring rope
stations=[(-2,.77),(.6,.75),(1.32,.6),(1.88,.27),(1.99,0)]
for sign in (-1,1):
 pts=[(x*sign,y,.35+.1*max(0,y-.6)) for y,x in stations]
 low=[(x*.76,y,-.15) for x,y,z in pts]
 o=mesh('L1',pts+low,[(i,i+1,i+6,i+5) for i in range(4)],boat)
 o.modifiers.new('Hull','SOLIDIFY').thickness=.025
 line(pts,.033,edge);line([(x,y,z-.045) for x,y,z in pts],.026,black)
 for y,x in stations[1:3]:line([(sign*(x-.04),y,.34),(sign*(x*.78),y,.04)],.023,boat)
box((0,.1,.036),(1.19,3.2,.015),boat)
box((0,1.14,.296),(1.24,.32,.057),wood,.015)
for j in range(4):line([(.09+(.16+j*.016)*cos(i*.1),1.14+.112*sin(i*.1),.341+j*.012) for i in range(64)],.01,rope)
line([(.1,1.13,.37),(.11,1.33,.33),(.05,1.6,.25),(0,1.97,.5)],.014,rope)
def lathe(profile,m):
 N=36
 v=[(r*cos(i*2*pi/N),r*sin(i*2*pi/N),z) for z,r in profile for i in range(N)]
 f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(profile)-1) for i in range(N)]
 f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 o=mesh(m.name,v,f,m)
 for p in o.data.polygons:p.use_smooth=True
 return o
prof=[(0,.039),(.007,.047),(.02,.049)]
for z in [.036,.059,.082,.177,.2,.223]:prof.extend([(z-.006,.048),(z,.044),(z+.006,.048)])
prof.extend([(.244,.047),(.263,.039),(.28,.021),(.29,.016)])
bottle=lathe(prof,pet);lid=lathe([(.288,.018),(.291,.019),(.31,.019),(.312,.017)],cap)
for i in range(6):
 for j in range(4):
  jitter=random.uniform(-.014,.014)
  for obj in [bottle,lid]:
   o=obj if i==j==0 else obj.copy()
   if o!=obj:sc.collection.objects.link(o)
   o.location=((i-2.5)*.103+.04,.29+j*.106+jitter,.044)
# Loose bottle, with the cap toward the low camera
for obj in [bottle,lid]:
 o=obj.copy();sc.collection.objects.link(o)
 o.rotation_euler=(pi/2,0,.92);o.location=(-.26,.15,.093)
for x in [-.46,-.36,.41,.51]:
 box((x,.36,.049),(.03,1.96,.018),boat,.006)
for m in [white,wood,blue,rust]:bump(m,13,.009)
def house(x,y,w,paint,roof,h):
 box((x,y,h/2-.5),(w,4,h+1),paint,.025)
 for side in (-1,1):
  a=-side*.56
  box((x,y+side*1.14,h+.68),(w+.5,2.77,.12),roof,.015,a)
  for i in range(1,10):
   d=i*.25
   box((x,y+side*d,h+1.47-.627*d),(w+.5,.043,.039),roof,0,a)
 box((x+w*.21,y+.5,h+1.21),(.39,.48,1.52),rust,.015)
 box((x+w*.21,y+.5,h+2),(.48,.57,.1),slate)
 for dx in [-w*.28,w*.23]:
  X=x+dx
  box((X,y-2.03,h-.98),(1.13,.1,1.49),white,.012)
  box((X,y-2.09,h-.98),(.99,.06,1.33),dark)
  box((X,y-2.14,h-.98),(.045,.03,1.35),white)
  box((X,y-2.14,h-.79),(1,.03,.044),white)
  box((X,y-2.15,h-1.7),(1.26,.24,.1),white)
 for dx in [-1,1]:
  box((x+dx*w/2,y,h+.18),(.05,3.54,.4),paint)
  mesh('Gable',[(x+dx*w/2,y+d,h+z) for d,z in [(-2,0),(2,0),(0,1.39)]],[(0,1,2)],paint)
  for off in [-.84,.84]:
   box((x+dx*(w/2+.011),y+off,h-.93),(.048,.83,1.23),dark)
   box((x+dx*(w/2+.043),y+off,h-.93),(.035,.05,1.23),white)
for i in range(4):
 for side in [-1,1]:
  house(side*(5.6+i*.4),10+7*i+side*1.3,5.9,random.choice([white,wood,edge]),random.choice([slate,rust]),random.uniform(1.25,2.38))
house(.2,32,8,white,slate,2.8)
# Half-submerged garden gates
for sign,y in [(-1,4.6),(1,7.6)]:
 x=sign*2.35
 for i in range(28):
  X=x+sign*.115*i;h=.78+.09*cos(i*.38)
  box((X,y,h/2-.2),(.105,.056,h+.4),blue if sign<0 else wood,.007)
 for d in [0,1.5,3.17]:
  box((x+sign*d,y-.02,.35),(.14,.14,1.46),slate,.015)
  box((x+sign*d,y-.02,1.1),(.2,.2,.08),edge)
 for i in range(40):
  box((x,y+.136*i,.23),(.07,.12,.87+.08*sin(i*.36)),blue if sign<0 else wood)
for x in [-2.9,3.1]:
 for y in [10,23]:
  line([(x,y,-1),(x+.18,y,6)],.069,wood)
  line([(x-.5,y,5.7),(x+.8,y,5.7)],.058,slate)
  for dx in [-.36,.63]:line([(x+dx,y+i*.65,5.7-.85*sin(i*pi/20)) for i in range(21)],.013,black)
for x,y in [(-3.9,5.8),(4.2,9),(-3.5,13),(4.9,17),(-6.1,18),(3.1,26),(-2.2,29)]:
 line([(x,y,-1),(x+.23,y,2.9),(x,y,5)],.135,bark)
 for j in range(15):
  pos=(x+random.uniform(-1.6,1.6),y+random.uniform(-1.35,1.35),random.uniform(3.1,5.8))
  line([(x+.15,y,2.2),pos],.046,bark)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(.7,1.42),location=pos)
  o=finish(bpy.context.object,random.choice(leaves),'Foliage')
  for v in o.data.vertices:v.co*=random.uniform(.79,1.22)
# Branch tips carry individual clusters of leaves
  o.scale=(.54,.54,.42)
  for poly in o.data.polygons:poly.use_smooth=True
  verts=[];faces=[]
  for leaf in range(1250):
   ang=random.random()*2*pi;z=random.uniform(-1,1);rho=random.random()**.33
   radius=rho*(1-z*z)**.5
   center=Vector(pos)+Vector((radius*cos(ang),radius*sin(ang),z*rho*.87))
   length=random.uniform(.07,.17)
   tangent=Vector((cos(ang),sin(ang),random.uniform(-1,1)))*length
   side=Vector((-sin(ang),cos(ang),random.uniform(-1,1)))*length*.44
   verts.extend((center-tangent,center+side,center+tangent,center-side))
   faces.append(tuple(range(leaf*4,leaf*4+4)))
  mesh('Leaf clusters',verts,faces,random.choice(leaves))
bpy.ops.object.light_add(type='SUN',location=(6,2,8))
sun=bpy.context.object;sun.rotation_euler=(.6,.64,.4);sun.data.energy=2.1;sun.data.angle=.36;sun.data.color=(1,.86,.72)
bpy.ops.object.camera_add(location=(0,-1.13,1.02))
cam=bpy.context.object;sc.camera=cam
cam.data.lens=26
cam.rotation_euler=(Vector((-.43,4,-.61))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=3;cam.data.dof.aperture_fstop=13
sc.render.filepath=str(out/'A2.png')
sc.render.use_file_extension=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'A2.blend'),compress=True)
start=time.monotonic()
bpy.ops.render.render(write_still=True)
print('A2 CPU render seconds',round(time.monotonic()-start,2))
cam.location=(.22,-.39,.18)
focus=Vector((-.025,-.03,.095))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=43
cam.data.dof.focus_distance=(focus-cam.location).length
cam.data.dof.aperture_fstop=3.5
sc.render.filepath=str(out/'A1.png')
start=time.monotonic()
bpy.ops.render.render(write_still=True)
print('A1 CPU render seconds',round(time.monotonic()-start,2))
