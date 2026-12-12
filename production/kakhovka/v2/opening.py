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
sc.cycles.use_adaptive_sampling=False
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
p.inputs['Transmission Weight'].default_value=1.0;p.inputs['IOR'].default_value=1.36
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
# A single moving boat coordinate system
def pivot(name):
 obj=bpy.data.objects.new(name,None);sc.collection.objects.link(obj);return obj
hull=pivot('L1 | boat motion')
rolling=pivot('B1 | roll')
rolling.parent=hull
for obj in (bottle,lid):
 o=obj.copy();sc.collection.objects.link(o);o.parent=rolling;o.location=(0,0,0)
for i in range(52):
 ang=2*pi*i/52
 fluting=box((.01895*cos(ang),.01895*sin(ang),.301),(.001,.0011,.018),cap)
 fluting.parent=rolling;fluting.rotation_euler.z=ang
ring=lathe([(.282,.018),(.284,.019),(.287,.019)],cap);ring.parent=rolling
for p in lid.data.polygons[-2:]:p.use_smooth=False
for p in bottle.data.polygons[-2:]:p.use_smooth=False
drop=material('Dew',(.21,.32,.34),.055,.34)
def sphere_group(name,beads,mat):
 verts=[];faces=[]
 for x,y,z,r,h in beads:
  top=len(verts)
  for j in range(5):
   for k in range(8):
    a=pi*(j/4-.5);b=k*pi/4
    verts.append((x+r*cos(a)*cos(b),y+r*cos(a)*sin(b),z+h*sin(a)))
    if j<4:
     v=top+j*8+k;w=top+j*8+(k+1)%8
     faces.append((v,w,w+8,v+8))
 obj=mesh(name,verts,faces,mat)
 for p in obj.data.polygons:p.use_smooth=True
 return obj
rng=random.Random(44)
beads=[]
for i in range(290):
 a=rng.uniform(0,2*pi);r=rng.uniform(.0004,.0022);z=rng.uniform(.025,.236)
 beads.append((.0477*cos(a),.0477*sin(a),z,r,r*1.35))
sphere_group('Condensation',beads,drop).parent=rolling
beads=[]
for i in range(1250):
 r=.0004+.006*rng.random()**4
 beads.append((rng.uniform(-.57,.57),rng.uniform(-.68,.78),.0435,r,r*.44))
sphere_group('Spray',beads,drop)
for x in [-.49,.41,.51]:
 box((x,.36,.049),(.03,1.96,.018),boat,.006)
# Deck rib parallel to the bottle
# Stop at deck rib. Side contact between the bottle and the radiused top edge.
axis=Vector((sin(.92),-cos(.92),0))
normal=Vector((-cos(.92),-sin(.92),0))
gap=.0075-.003+math.sqrt((.049+.003)**2-(.0925-(.051+.0075-.003))**2)
rail_center=Vector((-.232,.136,.051))+axis*.15+normal*(.155+gap)
rail=box(rail_center,(.396,.015,.015),boat,.003)
rail.rotation_euler.z=.92-pi/2
for o in list(sc.objects):
 if o!=hull and o!=sea and not o.parent:o.parent=hull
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
# Weathered colour, pearly sky, raking light
for m,scale in [(wood,7),(boat,12),(white,4),(rust,5),(blue,6),(slate,6),(water,1.2)]:
 t=m.node_tree;bs=t.nodes.get('Principled BSDF');base=bs.inputs['Base Color'].default_value[:3]
 coord=t.nodes.new('ShaderNodeTexCoord');noise=t.nodes.new('ShaderNodeTexNoise')
 noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=6
 ramp=t.nodes.new('ShaderNodeValToRGB')
 for e,k,pos in zip(ramp.color_ramp.elements,[.54,1.15],[.32,.68]):
  e.color=(*[x*k for x in base],1);e.position=pos
 t.links.new(coord.outputs['Object'],noise.inputs['Vector']);t.links.new(noise.outputs['Fac'],ramp.inputs[0]);t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
pet.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.042
pet.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.73,.9,.97,1)
sc.cycles.transmission_bounces=5
sc.cycles.max_bounces=7
sc.cycles.sample_clamp_indirect=3
sky.inputs[1].default_value=.73
sun.data.energy=3.35;sun.rotation_euler=(.88,.8,.24)
sun.data.color=(1,.76,.53);sun.data.angle=.21
sc.view_settings.look='AgX - Medium High Contrast'
for loc,power,w in [((-1.4,.15,1.1),32,.38),((2.3,1.1,2.1),64,.7)]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 light=bpy.context.object;light.data.energy=power;light.data.shape='RECTANGLE'
 light.data.size=w;light.data.size_y=2.2
 light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
# A blue gate with a frame and pickets visible above flood level
for x in [-2.32,-3.85]:
 box((x,4.52,.62),(.085,.075,1.55),blue,.01)
for z in [.72,1.28]:
 box((-3.08,4.52,z),(1.6,.056,.071),blue,.007)
for i in range(10):
 x=-2.42-i*.15
 box((x,4.52,1.04),(.028,.03,.69),blue,.004)
for x in [-2.33,-3.84]:
 box((x,4.52,1.41),(.135,.14,.06),edge,.008)
for x,y in [(-2.9,10),(3.1,10)]:
 for h in [4.1,4.25]:
  line([(x+.14,y,h),(x*.4,y,h)],.022,slate)
 line([(x*.4,y,4.09),(x*.4,y,4.26)],.026,slate)
 box((x*.4,y,4.04),(.43,.21,.08),slate,.028)
sc.render.fps=24;sc.frame_start=1;sc.frame_end=144
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.filepath=str(out/'rendered')+'/f'
bpy.context.preferences.filepaths.save_version=0
cam.data.clip_start=.01;cam.data.dof.use_dof=True
def smooth(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def key(o,**kwargs):
 for k,v in kwargs.items():
  setattr(o,k,v);o.keyframe_insert(data_path=k,frame=frame)
for frame in range(1,145):
 t=(frame-1)/24
 u=smooth((t-2.1)/3.35);v=smooth((t-2.65)/2.45)
 key(sea,location=(.088*t,-.152*t,-.022))
 key(hull,location=(.025*sin(2*t),.148*t,.009*sin(t*3)),rotation_euler=(.014*sin(t*3),.028*sin(2.45*t+.6),.012*sin(t*1.4)))
 s=min(1,t/1.53);travel=.155*s*s
 if t>1.53:travel-=.014*abs(sin((t-1.53)*10))*math.exp(-5*(t-1.53))
 key(rolling,location=(-.232-.606*travel,.136-.795*travel,.0925),rotation_euler=(pi/2,0,.92))
 for part in rolling.children:
  part.rotation_euler.z=travel/.049
  part.keyframe_insert(data_path='rotation_euler',frame=frame)
 centre=Vector((.011-.606*travel,-.05-.795*travel,.0925))
 start=Vector((.15+.09*sin(t*1.1),-.48-.11*smooth(t/2.1),.19+.075*smooth(t/2.1)))
 end=Vector((.06,-1.23,1.05))
 pos=start.lerp(end,u)+hull.location
 target=centre.lerp(Vector((-.78,4,-.24)),u)+hull.location
 key(cam,location=pos,rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler())
 key(cam.data,lens=46-19*u)
 key(cam.data.dof,focus_distance=(centre+hull.location-pos).length*(1-v)+v*3.9,aperture_fstop=5.8+9*u)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'opening.blend'),compress=True)
if os.getenv('RENDER'):
 sc.render.use_overwrite=False
 bpy.ops.render.render(animation=True)
for f in [int(i) for i in os.getenv('CHECK','').split(',') if i]:
 sc.frame_set(f);sc.render.filepath=str(out/f'test{f}.png')
 bpy.ops.render.render(write_still=True)
