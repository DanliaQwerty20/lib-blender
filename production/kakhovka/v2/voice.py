"""Scratch voice for internal timing only. Uses existing local Silero model."""
from pathlib import Path
import wave
import torch
import numpy as np
torch.set_num_threads(2)
model_file=next((Path.home()/'.cache/torch/hub').rglob('v5_cis_base_nostress.pt'))
model=torch.package.PackageImporter(str(model_file)).load_pickle("tts_models","model")
out=Path(__file__).parent
for voice in ['ru_igor','ru_roman','ru_alexandr']:
 for index,text in enumerate(['Зач+ем везт+и в+оду...', 'туд+а, где ц+елые +улицы уж+е под вод+ой?']):
  x=model.apply_tts(text=text,speaker=voice,sample_rate=48000,put_accent=False,put_yo=False).numpy()
  idx=np.flatnonzero(abs(x)>.003)
  x=x[max(0,idx[0]-2000):idx[-1]+3400]
  print(voice,index,len(x)/48000,flush=True)
  with wave.open(str(out/f'{voice}{index}.wav'),'wb') as f:
   f.setparams((1,2,48000,0,'NONE',''))
   f.writeframes((x*25700/np.max(abs(x))).astype('<i2').tobytes())