from pathlib import Path
import subprocess as sp
import os
os.chdir(Path(__file__).parent)
def run(*args):
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*args],check=True)
frames=['-framerate','24','-start_number','1','-i','rendered/f%04d.png']
grade='hqdn3d=1.6:1.2:3:2,eq=contrast=1.035:saturation=0.89:gamma=1.04,vignette=PI/6,scale=1080:1920:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p'
for preview in [1,38,86,144]:
 if Path(f'rendered/f{preview:04d}.png').is_file():
  run('-i',f'rendered/f{preview:04d}.png','-vf',grade+f',setpts=PTS+{(preview-1)/24}/TB,ass=titles.ass,scale=405:720','-frames:v','1',f'proof{preview}.png')
if not all(Path(f'rendered/f{i:04d}.png').exists() for i in range(1,145)):
 print('Preview only');quit()
for master in [True,False]:
 vf=grade+(',ass=titles.ass' if master else '')
 run(*frames,'-i','scratch.wav' if master else 'ambience.wav','-vf',vf,'-t','6','-c:v','libx264','-preset','fast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','opening.mp4' if master else 'clean.mp4')
