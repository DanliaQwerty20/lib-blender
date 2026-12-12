"""Compile silent visual edit from A1–A8 at 24 fps, no subtitles or narration."""
from pathlib import Path
import os, subprocess as sp
os.chdir(Path(__file__).parent)
cmd=['ffmpeg','-v','error','-y','-i','../v2/clean.mp4','-i','river.mp4']
for folder,n in [('pier',72),('exchange2',84),('pour3',72)]:
 if not all(Path(folder,f'{i:03}.png').is_file() for i in range(n)):
  raise ValueError(folder+' is incomplete')
 cmd+=['-framerate','12','-i',folder+'/%03d.png']
def tag(text,y,size=19,light=False):
 font='C\\:/Windows/Fonts/arialbd.ttf'
 ink,box=('0x152d30','0xf7efdf') if light else ('white','0x0e2024@0.78')
 return f"drawtext=fontfile='{font}':text='{text}':fontsize={size}:x=36:y={y}:fontcolor={ink}:box=1:boxcolor={box}:boxborderw=8"
filters=[]
for i in range(5):
 fx=['fps=24','scale=540:960:flags=lanczos','setsar=1','format=yuv420p']
 if i>1:
  fx+=['hqdn3d=2.4:1.8:3:2','eq=contrast=1.03:saturation=0.88','vignette=PI/6']
 if i!=1:fx.append(tag('ИЛЛЮСТРАЦИЯ',73,15))
 if i==0:fx.append(tag('ЮГ УКРАИНЫ   /   ИЮНЬ 2023',108,18,True))
 if i==2:fx.append(tag('Каховское водохранилище',111,19,True))
 if i==3:
  fx.append(tag('ДО 1 МЛН ЧЕЛОВЕК',687,30,True))
  fx.append(tag('без питьевой воды  /  оценка ЮНИСЕФ',731,18))
 if i==4:fx.append('fade=out:st=5.55:d=0.45')
 filters.append(f'[{i}:v]'+','.join(fx)+f'[p{i}]')
filters.append('[p0][p1][p2][p3][p4]concat=n=5:v=1:a=0,scale=1080:1920:flags=lanczos,setsar=1[master]')
sp.run(cmd+['-filter_complex',';'.join(filters),'-map','[master]','-an','-r','24','-c:v','libx264','-preset','veryfast','-crf','16','-movflags','+faststart','kakhovka-42s.mp4'],check=True)
