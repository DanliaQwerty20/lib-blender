"""Additional staging for the silent picture cut. bpy 5.2."""
from pathlib import Path
import math, os, sys, random, time
from math import sin, cos, pi
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]/'studio'))
from render import prop, point
random.seed(317)
def reset():
 global sc,cam
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.world=bpy.data.worlds.new("Sky")
 sc.world.use_nodes=True
 bg=sc.world.node_tree.nodes.get('Background')
 bg.inputs[0].default_value=(.51,.64,.76,1)
 bg.inputs[1].default_value=.82
 bpy.ops.object.camera_add()
 sc.camera=cam=bpy.context.object
 cam.data.clip_start=.01
 cam.data.clip_end=350
 cam.data.dof.use_dof=True
 sc.view_settings.look='AgX - Medium High Contrast'
def mat(name,c,r=.58,tex=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;bs=t.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if tex:
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=tex;n.inputs['Detail'].default_value=6
  coord=t.nodes.new('ShaderNodeTexCoord')
  t.links.new(coord.outputs['Object'],n.inputs['Vector'])
  ramp=t.nodes.new('ShaderNodeValToRGB')
  for el,k,p in zip(ramp.color_ramp.elements,[.22,1.58],[.28,.72]):
   el.color=(*[x*k for x in c],1);el.position=p
  t.links.new(n.outputs['Fac'],ramp.inputs[0]);t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
  b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.028/tex
  t.links.new(n.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs[0],bs.inputs['Normal'])
 return m
def style(o,m,parent=None):
 o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def cube(pos,size,m,bevel=0,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
 o=bpy.context.object;o.dimensions=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  b=o.modifiers.new('Edges','BEVEL');b.width=bevel;b.segments=2
 return style(o,m,parent)
def tube(coords,r,m,parent=None):
 d=bpy.data.curves.new('Cord','CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
 s=d.splines.new('POLY');s.points.add(len(coords)-1)
 for p,co in zip(s.points,coords):p.co=(*co,1)
 o=bpy.data.objects.new(m.name,d);sc.collection.objects.link(o)
 return style(o,m,parent)
def cyl(pos,r,h,m,parent=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=pos)
 return style(bpy.context.object,m,parent)
def light(pos,energy,size,color=(1,.8,.58),target=(0,0,0)):
 bpy.ops.object.light_add(type='AREA',location=pos)
 lamp=bpy.context.object;lamp.data.energy=energy;lamp.data.size=size;lamp.data.color=color
 point(lamp,target)
def sun():
 bpy.ops.object.light_add(type='SUN')
 o=bpy.context.object;o.rotation_euler=(.88,.97,-.38)
 o.data.energy=3.1;o.data.angle=.13;o.data.color=(1,.78,.53)
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def look(pos,dest,lens,fstop=7):
 cam.location=pos;point(cam,dest);cam.data.lens=lens
 cam.data.dof.focus_distance=(Vector(dest)-cam.location).length
 cam.data.dof.aperture_fstop=fstop
def pier():
 reset();sun()
 mud=mat("Wet bank",(.182,.106,.062),.41,2.4)
 water=mat('Water',(.08,.174,.198),.12,3)
 timber=mat('Timber',(.16,.075,.035),.74,7)
 tar=mat('Stain',(.042,.032,.021),.5,4)
 twine=mat('Twine',(.39,.28,.155),.82,12)
 stone=mat('Silt',(.133,.11,.08),.5,4)
 cube((0,2,-.18),(140,26,.36),mud).rotation_euler.x=-.012
 cube((0,55,-.155),(220,94,.05),water)
 for i in range(36):
  x=random.uniform(-54,54)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,random.uniform(45,69),-.55))
  o=style(bpy.context.object,stone);o.scale=(random.uniform(3,12),6,random.uniform(.9,2.3))
 for i in range(220):
  x=random.uniform(-6,6);y=random.uniform(-2,13);r=random.uniform(.024,.146)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r,location=(x,y,.024-.012*y))
  o=style(bpy.context.object,stone);o.scale=(1.42,.84,.42)
 for i in range(32):
  y=random.uniform(-1,11);x=random.uniform(-5,5)
  tube([(x+j*.125,y+.04*sin(j*2.7),.029-.012*y) for j in range(6)],.009,tar)
 for side in (-1,1):
  x=.76*side
  cube((x,4.2,1.22),(.14,9.3,.16),timber,.015)
  for i in range(5):
   y=i*2.16
   cyl((x,y,.94),.111,2.42,timber)
   cyl((x,y,.228),.114,.74,tar)
   for j in range(4):cyl((x,y,1.95+j*.028),.125,.026,twine)
   if i<4:tube([(x,y+2.16*j/24,2-.22*sin(pi*j/24)) for j in range(25)],.022,twine)
  for y in (11,13,15,17,19):
   cyl((x,y,.54),.107,1.6,timber)
 for i in range(41):
  plank=cube((0,i*.22,1.334),(1.54,.207,.082),timber,.009)
  plank.rotation_euler.z=random.uniform(-.012,.012)
  if i>36:plank.rotation_euler.x=-.08*(i-36)
 # Weathered mooring line hanging from the end of the pier
 tube([(.72+.18*sin(j/6),8.65+j*.027,1.97-j*.055) for j in range(37)],.026,twine)
 def pose(t):
  look((3.45-2.05*t,3.8+2.3*t,.72+.58*t),(.38,9,1.08-.32*t),31)
 return pose
def empty(name):
 obj=bpy.data.objects.new(name,None);sc.collection.objects.link(obj);return obj
def flask():
 prop(dict(asset="blue_cap",height=.312,at=(0,0,0)))
 return bpy.data.objects['blue_cap']
def ell(p,r,m,par):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=p)
 obj=style(bpy.context.object,m,par);obj.scale=r
 for face in obj.data.polygons:face.use_smooth=True
 return obj
def glove(side,suit,ivory):
 # hands reach from opposite sides; the palm sits behind the bottle
 wrist=empty("Sleeve")
 cube((side*.295,.024,0),(.39,.119,.131),suit,.046,wrist)
 cube((side*.126,.02,0),(.052,.109,.115),suit,.021,wrist)
 ell((side*.084,.018,0),(.06,.036,.039),ivory,wrist)
 ell((side*.046,.024,0),(.049,.038,.047),ivory,wrist)
 for i in range(4):
  z=.031-i*.02
  pts=[(side*x,y,z+dz) for x,y,dz in [(.047,.042,0),(.017,.057,.002),(-.017,.055,0),(-.043,.036,-.003),(-.052,.016,-.005+i*.002)]]
  tube(pts,.009,ivory,wrist)
  for v in pts[1:]:ell(v,(.0094,.0096,.0094),ivory,wrist)
 pts=[(side*.08,-.002,.023),(side*.061,-.029,.016),(side*.033,-.048,.012),(side*.003,-.058,.014)]
 tube(pts,.014,ivory,wrist)
 for v in pts:ell(v,(.014,.014,.014),ivory,wrist)
 return wrist
def neighbourhood():
 gate=mat("Blue gate",(.026,.123,.29),.45,5)
 plaster=mat("Plaster",(.46,.385,.283),.6,3)
 roof=mat("Tile",(.182,.057,.017),.5,5)
 ink=mat("Window",(.012,.027,.044),.21)
 flood=mat("Floodwater",(.094,.071,.046),.13,4)
 lake=cube((0,1,-.086),(36,36,.15),flood)
 for i in range(-3,4):
  x=i*3.3
  cube((x,6,.55),(3.1,2,2.65),plaster)
  for k in (-1,1):
   cube((x+k*.77,5.98,2.25),(1.93,2.5,.15),roof).rotation_euler.y=k*.5
   cube((x+k*.74,4.98,.73),(.73,.1,1.12),ink)
   cube((x+k*.74,4.91,.73),(.04,.055,1.15),plaster)
 for i in range(24):
  cube((-1.5+.109*i,1.35,.28),(.089,.065,.85+.082*cos(i*.48)),gate,.009)
 for x in (-.74,.73):
  cube((x,1.37,.48),(.12,.12,1.18),gate)
 return lake
def handover():
 reset();sun()
 lake=neighbourhood()
 ivory=mat('Sculpture',(.71,.68,.59),.42)
 left=glove(-1,mat('Green',(.023,.087,.073),.51,42),ivory)
 right=glove(1,mat('Yellow',(.64,.255,.022),.46,38),ivory)
 b=flask()
 light((-1,-1,2),55,.8)
 def pose(t):
  enter=smooth(t/.32);take=smooth((t-.37)/.19);release=smooth((t-.59)/.20);leave=smooth((t-.81)/.19)
  x=-.185*(1-enter)+.23*leave;z=.534+.068*enter+.012*sin(t*8)+.045*leave
  b.location=(x,0,z);left.location=(x-.37*release,0,z+.068-.052*release)
  right.location=(x+.39*(1-take),0,z+.177+.038*(1-take))
  lake.location.y=t*.88
  look((.134-.24*t,-.86+.19*t,.87),(.50*x,0,.758),45,4.8)
 return pose
def pouring():
 reset();sun()
 lake=neighbourhood()
 oak=mat('Counter',(.21,.108,.045),.56,12)
 cube((0,0,.32),(2,.54,.08),oak,.011)
 for x in (-.41,.4):cube((x,.32,.82),(.064,.08,1.32),oak)
 cube((0,.32,.38),(1.3,.1,.05),oak)
 glass=mat("Glass",(.8,.914,.98),.058)
 bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=1
 bs.inputs['IOR'].default_value=1.38
 tree=glass.node_tree
 transparent=tree.nodes.new('ShaderNodeBsdfTransparent')
 mix=tree.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.48
 tree.links.new(bs.outputs[0],mix.inputs[1]);tree.links.new(transparent.outputs[0],mix.inputs[2])
 tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs[0])
 inside=mat('Drink',(.69,.86,.95),.095)
 inside.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.82
 # open taper with an inset base
 profile=[(.031,.36),(.041,.493),(.039,.493),(.029,.37)]
 verts=[(r*cos(i*pi/32),r*sin(i*pi/32),z) for r,z in profile for i in range(64)]
 faces=[(j*64+i,j*64+(i+1)%64,j*64+64+(i+1)%64,j*64+64+i) for i in range(64) for j in range(3)]+[tuple(reversed(range(64))),tuple(range(192,256))]
 mesh=bpy.data.meshes.new("Glass");mesh.from_pydata(verts,[],faces)
 o=bpy.data.objects.new("Glass",mesh);sc.collection.objects.link(o);style(o,glass)
 for f in mesh.polygons[:64]:f.use_smooth=True
 for f in mesh.polygons[128:192]:f.use_smooth=True
 
 fill=cyl((0,0,.37),.031,1,inside)
 jet=tube([(0,0,0)]*33,.004,inside)
 cap=mat('Blue',(.008,.093,.59),.38)
 cyl((-.089,-.014,.372),.019,.024,cap)
 b=flask()
 for part in b.children_recursive:
  if part.type=='MESH' and part.data.materials and 'cap' in part.data.materials[0].name:part.hide_render=True
 light((-.63,.16,1.1),19,.61,target=(0,0,.51))
 def pose(t):
  start=smooth(t/.32);end=smooth((t-.76)/.24)
  a=-1.33-.79*start+.94*end
  neck=Vector((.034+.10*(1-start)+.105*end,0,.65+.08*(1-start+end)))
  b.rotation_euler.y=a;b.location=neck-Vector((sin(a),0,cos(a)))*.29
  amount=smooth((t-.21)/.65);h=.002+.096*amount
  fill.scale.z=h;fill.scale.x=fill.scale.y=1+.155*amount;fill.location.z=.37+h/2
  f=smooth((t-.208)/.08)*(1-smooth((t-.76)/.075))
  jet.hide_render=f<.01
  jet.data.bevel_depth=.0048*f
  for i,q in enumerate(jet.data.splines[0].points):
   k=i/32
   q.co=(neck.x*(1-k)-.017*k+.0008*sin(i*.49+t*73),.0007*sin(t*96+i*.32),neck.z-(neck.z-.37-h)*(.08*k+.92*k*k),1)
   q.radius=1.25-.52*k+.09*sin(74*t-i*.55)
  lake.location.y=.49*t
  look((-.1+.112*t,-.66+.092*t,.582),(.012,0,.524),49,7)
 return pose
SHOTS=[('pier',pier,72),('exchange',handover,84),('pour',pouring,72)]
def render(name,make,n):
 pose=make();sc.render.engine="CYCLES"
 sc.cycles.samples=4;sc.cycles.max_bounces=10;sc.cycles.transmission_bounces=9;sc.cycles.use_denoising=True
 sc.render.resolution_x=288;sc.render.resolution_y=512;sc.render.resolution_percentage=100
 sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGB'
 folder=D/({"pier":"pier","exchange":"exchange2","pour":"pour3"}[name]);folder.mkdir(exist_ok=True)
 for i in (range(n) if os.getenv('ALL') else [0,n//2,n-1]):
  frame=folder/f'{i:03}.png'
  if frame.exists():continue
  pose(i/(n-1));sc.render.filepath=str(folder/'tmp.png')
  bpy.ops.render.render(write_still=True)
  (folder/'tmp.png').replace(frame)
if __name__=='__main__':
 for name,make,n in SHOTS:
  if name in sys.argv:render(name,make,n)
