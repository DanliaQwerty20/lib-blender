"""Short original foley and timing mix. No samples except optional scratch speech."""
from pathlib import Path
import wave
import numpy as np
root=Path(__file__).parent
rng=np.random.default_rng(140)
rate=48000
t=np.arange(rate*6)/rate
pi=np.pi
def env(x,a,b):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def noise(n,lo,hi):
 freq=np.fft.rfftfreq(n,1/rate)
 spectrum=np.fft.rfft(rng.normal(size=n))
 y=np.fft.irfft(spectrum*np.exp(-(freq/hi)**2)*(1-np.exp(-(freq/lo)**2)),n=n)
 return y/(y.std()+1.e-10)
def write(name,x):
 with wave.open(str(root/(name+'.wav')),'wb') as f:
  f.setparams((2,2,rate,0,'NONE',''))
  f.writeframes((x.clip(-1,1)*32766).astype('<i2').tobytes())
def voice(name):
 with wave.open(str(root/(name+'.wav')),'rb') as f:
  x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768
  x=x/(np.sqrt(np.mean(x*x))+.00001)*.123
  return x
def add(bus,time,x,pan=0):
 i=round(rate*time);n=min(len(bus)-i,len(x))
 bus[i:i+n]+=np.outer(x[:n],np.sqrt([1-pan,1+pan]))
bed=np.zeros((len(t),2))
reveal=env(t,2.4,4.7)
for channel in range(2):
 bed[:,channel]+=noise(len(t),57,230)*.006
 bed[:,channel]+=noise(len(t),420,5300)*(.001+.0035*reveal)
 for start in [-.7,.35,1.9,3.15,4.32,5.6]:
  d=t-start-.1*channel
  wash=np.exp(-((d-.55)/.43)**2)
  bed[:,channel]+=wash*(noise(len(t),135,690)*.008+noise(len(t),870,3400)*.0026)
  for _ in range(50):
   at=start+rng.normal(.54,.22)
   if at<0 or at>=5.96:continue
   f=rng.uniform(290,1620)
   u=np.arange(3600)/rate
   wavelet=np.sin(2*pi*f*(u+u*u*3.2))*np.exp(-u*96)*env(u,0,.0013)
   add(bed,at,wavelet*rng.uniform(.001,.008),rng.uniform(-.88,.88))
# Ribbed bottle on deck. The contact accelerates to frame 38.
for phase in np.linspace(.08,1,18):
 u=np.arange(3100)/rate
 sound=(np.sin(2*pi*173*u)+.44*np.sin(2*pi*361*u)+noise(len(u),360,1890)*.65)
 add(bed,1.53*np.sqrt(phase),sound*np.exp(-u*93)*env(u,0,.001)*(.004+.012*phase),.13-.34*phase)
for at,power in [(1.533,.16),(1.835,.065),(2.14,.017)]:
 u=np.arange(18000)/rate
 x=sum(np.exp(-decay*u)*amp*np.sin(2*pi*f*u) for f,amp,decay in [(104,.66,16),(281,.48,34),(586,.38,45),(1172,.2,56)])
 x+=noise(len(u),780,5800)*np.exp(-u*220)*.54
 add(bed,at,x*power*env(u,0,.0005),-.18)
# Distant low tonal layer and opening of the space.
for f,a in [(55,.018),(82.41,.016),(110.2,.009),(164.81,.004)]:
 add(bed,0,np.sin(2*pi*f*t+.4*np.sin(t*1.5))*a*(.28+reveal))
for side in [-.64,.64]:
 add(bed,0,noise(len(t),68,500)*np.exp(-((t-3.32)/.62)**2)*.021,side)
bed*=np.outer(env(t,0,.06)*(1-env(t,5.63,6)),[1,1])
write('ambience',bed)
mix=bed.copy()
for at,file in [(.18,'ru_roman0'),(2.62,'ru_roman1')]:
 x=voice(file)
 add(mix,at,x)
 for i in range(8):
  add(mix,at+.034+i*.016,x*(.03*.78**i),(-1)**i*.49)
write('scratch',np.tanh(mix*1.35))
