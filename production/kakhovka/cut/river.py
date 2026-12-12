"""A moving explanatory diagram, not a geographical flood extent."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,math,subprocess as sp
from functools import lru_cache
D=Path(__file__).parent
W,H=540,960
ivory='#f4eee0';ink='#182d30';teal='#98e1d8';warm='#ffbe68'
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
@lru_cache(None)
def font(size):
 return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
def txt(d,xy,s,sz,col=ivory,anchor='lm'):
 d.text(xy,s,font=font(sz),fill=col,anchor=anchor)
def panel(d,x,y,s,col=ivory):
 w=d.textlength(s,font=font(17))
 d.rectangle((x,y-16,x+w+20,y+16),fill=col)
 txt(d,(x+10,y),s,17,ink)
def path(y,dry=0,flood=0):
 x=264+27*math.sin(y*.016)+14*math.sin(y*.029)
 if y<475:
  width=18+(92+23*math.sin(y*.035)+9*math.sin(y*.081))*(1-dry*.92)*ease((476-y)/75)
 else:
  width=19+(100+28*math.sin(y*.024))*flood*ease((y-475)/110)
 return (x-width+4*math.sin(y*.18),x+width+6*math.sin(y*.092))
rng=np.random.default_rng(32)
bg=np.zeros((H,W,3),dtype=np.int16)
yy,xx=np.mgrid[:H,:W]
bg[:]=[28,49,49]
bg+=((3*np.sin(yy*.042+xx*.02)+rng.normal(0,2,(H,W)))[:,:,None]).astype(np.int16)
paper=Image.fromarray(bg.astype('uint8'))
d=ImageDraw.Draw(paper)
for i in range(-800,600,52):
 d.line((i,0,i+550,H),fill='#284040')
 d.line((0,i+840,W,i+510),fill='#284040')
for i in range(8):
 for j in range(7):
  x=69+i*53;y=592+j*31
  if abs(x-sum(path(y))/2)<46:continue
  d.rectangle((x,y,x+12,y+7),fill='#65736a')
  d.rectangle((x+17,y+7,x+26,y+22),fill='#4e635c')
def graphic(t):
 im=paper.copy();d=ImageDraw.Draw(im)
 onset=ease((t-4.6)/1.2)
 wet=ease((t-5.1)/4.5);dry=ease((t-10.45)/4.7)
 for y in range(0,H,2):
  a,b=path(y,dry,wet);old_a,old_b=path(y)
  if y<475:d.line((old_a,y,old_b,y),fill='#82694d',width=2)
  else:d.line((a,y,b,y),fill='#35777f',width=2)
  if y<475 or y<530 or y%31<26:
   d.line((a,y,b,y),fill='#328b9b' if y<475 else '#327d89',width=2)
  if y%16<8 and t>4.5:
   d.point((old_a,y),fill=ivory);d.point((old_b,y),fill=ivory)
  d.point((a,y),fill=teal);d.point((b,y),fill=teal)
 for i in range(20):
  y=140+((i*39+t*42)%688)
  if abs(y-475)<35 or (t<5 and y<475):continue
  l,r=path(y,dry,wet);x=(l+r)/2
  d.line([(x-5,y),(x,y+6),(x+5,y)],fill=teal,width=2)
 # explanatory labels
 d.rectangle((0,0,W,147),fill='#122628')
 panel(d,33,53,'06.06.2023',ivory)
 txt(d,(33,111),'КАХОВСКАЯ ГЭС',35)
 txt(d,(496,53),'УСЛОВНАЯ СХЕМА',14,teal,'rm')
 d.rectangle((0,839,W,H),fill='#122628')
 txt(d,(34,869),'ДНЕПР     /     ПО ТЕЧЕНИЮ  ↓',16,teal)
 txt(d,(34,904),'Границы показаны условно',15)
 x=sum(path(475))/2
 for side in [-1,1]:
  left,right=sorted([x+side*65,x+side*onset*33])
  d.rectangle((left,466,right,484),fill=warm)
  for k in range(0,int(right-left),9):d.line((left+k,466,left+k,484),fill=ink)
 if t<5.9:
  panel(d,35,212,'ВОДОХРАНИЛИЩЕ')
  txt(d,(36,254),'ВЫШЕ ПО ТЕЧЕНИЮ',14)
  panel(d,36,475,'ПЛОТИНА',warm)
  d.line((151,475,x-65,475),fill=warm,width=2)
  panel(d,35,757,'НИЖЕ ПО ТЕЧЕНИЮ')
 else:
  panel(d,35,547,'НИЖЕ ПЛОТИНЫ',teal)
  txt(d,(36,584),'Затопление',25)
  if t<10.6:panel(d,35,212,'ВОДОХРАНИЛИЩЕ')
  else:
   panel(d,35,212,'ВЫШЕ ПЛОТИНЫ',warm)
   txt(d,(36,251),'Обмеление',25)
  for sign in (-1,1):
   for y,a,dy in [(701,wet,1),(328,dry,-1)]:
    if a<.01:continue
    ox=sum(path(y))/2
    x1=ox+sign*(46 if dy==1 else 137);x2=x1+sign*dy*(15+59*a)
    col=teal if dy==1 else warm
    d.line((x1,y,x2,y),fill=col,width=4)
    d.polygon([(x2,y),(x2-sign*dy*13,y-8),(x2-sign*dy*13,y+8)],fill=col)
 return im
if __name__=='__main__':
 p=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-framerate','24','-i','-','-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','14',str(D/'river.mp4')],stdin=sp.PIPE)
 for frame in range(408):
  im=graphic(frame/24)
  if frame in [0,216,390]:im.resize((270,480)).save(D/f'map{frame}.png')
  p.stdin.write(im.tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('diagram failed')
