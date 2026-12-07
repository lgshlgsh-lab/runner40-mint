"""Original instrumental workout EDM; 120 BPM, 32 bars, seamless 64 s loop."""
import numpy as np,wave
sr=24000; bpm=120; beat=60/bpm; bars=32; dur=bars*4*beat; N=int(dur*sr)
rng=np.random.default_rng(12040)
drums=np.zeros(N); music=np.zeros(N)
def put(track,start,s):
 idx=(int(round(start*sr))+np.arange(len(s)))%N
 np.add.at(track,idx,s)
def time(d):return np.arange(int(sr*d))/sr
def freq(m):return 440*2**((m-69)/12)
def envelope(t,d,a=.008,r=.06):return np.minimum(t/a,1)*np.clip((d-t)/r,0,1)
def noisehp(n):
 x=rng.normal(0,1,n); return np.r_[0,np.diff(x)]*.707
# four-on-the-floor, short electronic kick with a descending sine pitch
t=time(.32); phase=2*np.pi*(46*t+85*.033*(1-np.exp(-t/.033)))
kick=.75*np.sin(phase)*np.exp(-t/0.075)*np.minimum(t/.002,1)+.035*noisehp(len(t))*np.exp(-t/.008)
t=time(.19); snare=(.20*noisehp(len(t))+.095*np.sin(2*np.pi*178*t))*np.exp(-t/.052)*envelope(t,.19,.003,.045)
t=time(.085);hat=.075*noisehp(len(t))*np.exp(-t/.025)*envelope(t,.085,.001,.015)
t=time(.18);openhat=.11*noisehp(len(t))*np.exp(-t/.065)*envelope(t,.18,.001,.035)
for k in range(bars*4):
 start=k*beat
 put(drums,start,kick)
 if k%4 in (1,3):put(drums,start,snare)
 put(drums,start+.25,openhat)
 put(drums,start+.125,hat*.58)
 put(drums,start+.375,hat*.8)
 if k%16==15:put(drums,start+.375,snare[:int(.095*sr)]*.6)
# minor-key bass, synth stabs and bright rhythmic arpeggios
chords=[(45,[57,60,64,69]),(41,[53,57,60,65]),(48,[55,60,64,67]),(43,[55,59,62,67])]
lead_patterns=[[76,79,81,79,76,74,72,74],[72,76,77,76,72,69,72,76],[76,79,84,79,76,74,72,76],[74,79,83,79,74,71,74,76]]
def tone(m,d,kind):
 t=time(d); f=freq(m); ph=2*np.pi*f*t
 if kind=='bass':
  y=.70*np.sin(ph)+.18*np.sin(2*ph)+.1*np.sin(3*ph)+.05*np.sin(5*ph)
  return y*envelope(t,d,.008,.045)
 if kind=='chord':
  y=sum((np.sin(ph*j)/j)*np.exp(-t*j*.9) for j in range(1,7))
  return y*envelope(t,d,.018,.1)*np.exp(-t/0.4)
 # rounded pluck lead, no harsh high-frequency peaks
 y=np.sin(ph)+.32*np.sin(ph*2)*np.exp(-t/.1)+.13*np.sin(ph*3)*np.exp(-t/.06)
 return y*envelope(t,d,.008,.07)*np.exp(-t/.19)
for b in range(bars):
 root,chord=chords[b%4]; start=b*2
 for j in range(8):
  at=start+j*.25+.10
  m=root-12+(12 if j in (3,7) else 0)
  put(music,at,.28*tone(m,.135,'bass'))
 for j in [1,3,5,7]:
  for m in chord:
   put(music,start+j*.25,.055*tone(m,.28,'chord'))
 for j,m in enumerate(lead_patterns[b%4]):
  amp=.12 if b%8>=4 else .075
  if j%2==0 or b%8>=4:put(music,start+j*.25,amp*tone(m,.23,'lead'))
# beat-synchronous pumping, short delay for synth depth
t=np.arange(N)/sr
pump=.40+.60*(1-np.exp(-(t%beat)/.095))
dry=music.copy()
music+=.20*np.roll(dry,int(.375*sr))+.10*np.roll(dry,int(.75*sr))
y=drums+music*pump
# gentle master saturation, intentionally below cue speech
y=np.tanh(y*1.1)
y=y/(np.sqrt(np.mean(y*y))+1e-12)*10**(-28/20)
y=np.clip(y,-.22,.22)
print('BPM',bpm,'duration',dur,'RMS dBFS',20*np.log10(np.sqrt(np.mean(y*y))),'peak dBFS',20*np.log10(np.max(np.abs(y))))
with wave.open('edm.wav','wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((y*32767).astype('<i2').tobytes())
