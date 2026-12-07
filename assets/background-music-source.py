import numpy as np,wave
from pathlib import Path
import hashlib, zipfile
sr=24000
beat=.5
bar=4*beat
dur=64
N=sr*dur
y=np.zeros(N)
def note(t0,midi,length,amp,kind):
 n=int(length*sr);t=np.arange(n)/sr; f=440*2**((midi-69)/12)
 if kind=='keys':
  env=np.minimum(t/.028,1)*np.exp(-t/0.9)*np.minimum((length-t)/.12,1)
  s=(np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t)*np.exp(-t/0.5)+.06*np.sin(6*np.pi*f*t))*env
 elif kind=='pad':
  env=np.minimum(t/.8,1)*np.minimum((length-t)/.85,1)
  s=(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*(f*1.003)*t)+.12*np.sin(4*np.pi*f*t))*env
 else:
  env=np.minimum(t/.07,1)*np.exp(-t/1.5)*np.minimum((length-t)/.2,1)
  s=(np.sin(2*np.pi*f*t)+.15*np.sin(4*np.pi*f*t))*env
 idx=(int(round(t0*sr))+np.arange(n))%N
 np.add.at(y,idx,amp*s)
chords=[(48,[60,64,67,71]),(45,[57,60,64,67]),(41,[57,60,64,65]),(43,[55,59,62,64]),(52,[59,62,64,67]),(45,[57,60,64,67]),(41,[57,60,64,67]),(43,[55,59,62,64])]
melody=[[76,79,74],[72,76,74],[72,69,71],[71,74,72],[76,74,71],[72,69,67],[69,72,76],[74,71,69]]
for k in range(32):
 start=k*bar
 root,notes=chords[k%8]
 note(start,root,2.8*2/3,.19,'bass')
 for m in notes:note(start-.35*2/3,m,3.8*2/3,.035,'pad')
 for i,m in enumerate([notes[0],notes[2],notes[1],notes[3]]):
  note(start+i*beat,m,1.55*2/3,.13,'keys')
 if k%4!=3:
  for off,m in zip([0,1,1.5],melody[k%8]):note(start+off,m,1.35*2/3,.085 if k%4!=1 else .055,'keys')
# circular reverb tails make the repeat continuous
dry=y.copy()
for delay,gain in [(0.083,.13),(.17,.10),(.29,.08),(.47,.055),(.83,.035)]:
 y+=gain*np.roll(dry,int(delay*sr))
# Deliberately quiet source for iOS (where HTML element volume may not be honored).
y=y/(np.sqrt(np.mean(y*y))+1e-12)*10**(-34/20)
y=np.clip(y,-.09,.09)
print('Music RMS dBFS',20*np.log10(np.sqrt(np.mean(y*y))),'peak',20*np.log10(np.max(np.abs(y))))
with wave.open('music.wav','wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((y*32767).astype('<i2').tobytes())
