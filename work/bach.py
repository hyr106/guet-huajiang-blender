# J. S. Bach, BWV 846, Prelude. 35-bar reading, Bach Gesellschaft XIV (1866).
# Notes checked against the public-domain CC0 OpenWTC score, pp. 1-3.
from pathlib import Path
import numpy as np,wave
home=Path(__file__).parent
S=44100
music=np.zeros((80*S,2),np.float32)
seed=np.random.default_rng(846)
bars=[
[60,64,67,72,76],[60,62,69,74,77],[59,62,67,74,77],[60,64,67,72,76],
[60,64,69,76,81],[60,62,66,69,74],[59,62,67,74,79],[59,60,64,67,72],
[57,60,64,67,72],[50,57,62,66,72],[55,59,62,67,71],[55,58,64,67,73],
[53,57,62,69,74],[53,56,62,65,71],[52,55,60,67,72],[52,53,57,60,65],
[50,53,57,60,65],[43,50,55,59,65],[48,52,55,60,64],[48,55,58,60,64],
[41,53,57,60,64],[42,48,57,60,63],[44,53,59,60,62],[43,52,55,59,62],
[43,50,55,60,64],[43,48,55,60,65],[43,50,55,59,65],[43,51,57,60,66],
[43,52,55,60,67],[43,50,55,60,65],[43,50,55,59,65],[36,48,55,58,64]]
tones={}
def tone(n):
 if n in tones:return tones[n]
 t=np.arange(5*S)/S;f=440*2**((n-69)/12)
 y=0
 for h,amp in enumerate([1,.52,.25,.21,.112,.089,.05,.028,.028,.019,.006,.008],1):
  w=2*np.pi*f*h*np.sqrt(1+.00014*h*h)
  p=seed.random()*6.28
  y+=amp*(np.sin(w*t+p)*.58+.25*np.sin(w*t*.99937+p)+.17*np.sin(w*t*1.0008+p))*np.exp(-t*(.58+.57*f/440+.31*h**1.12))
 y*=1-np.exp(-t*163)
 y+=.028*seed.normal(size=t.size)*np.exp(-t*120)*(1-np.exp(-t*450))
 tones[n]=y.astype('f');return tones[n]
def play(n,at,vel,d):
 i=int((at+seed.uniform(-.004,.004))*S);d=min(d,4.5)
 k=min(i+int((d+.46)*S),len(music))
 t=np.arange(k-i)/S
 y=tone(n)[:k-i]*np.exp(-np.maximum(t-d,0)*13)*vel*seed.uniform(.961,1.039)
 pan=.5+.22*(n-60)/27
 music[i:k]+=y[:,None]*np.sqrt([1-pan,pan])
T=.35
for i,b in enumerate(bars):
 dur=2.2+.033*np.cos(i*1.6)+(.08 if i in [3,10,18,23,31] else 0)
 for j,key in enumerate([0,1,2,3,4,2,3,4]*2):
  play(b[key],T+dur*j/16,[.86,.57,.63,.68,.82,.54,.61,.72][j%8]*(.84-.1*np.cos(.7*i)+i*.004),max(.36,dur*(.54 if j<8 else 1.015)-dur*j/16))
 T+=dur
for i,notes in enumerate([[36,48,53,57,60,65,60,57,60,57,53,57,53,50,53,50],[36,47,67,71,74,77,74,71,74,71,67,71,62,65,64,62]]):
 dur=[2.33,2.59][i]
 for j,n in enumerate(notes):
  play(n,T+dur*(j/16)**(1+i*.125),.73-.015*j,dur*(1-j/16) if j<2 else .59)
 T+=dur
for i,n in enumerate([36,48,64,67,72]):play(n,T+.009*i,.63,3.4)
print(T)
for ch in range(2):
 ir=seed.normal(size=2*S)*np.exp(-np.arange(S*2)/S*3.36);ir[:1050]=0
 ir=ir/np.linalg.norm(ir)
 n=2**22
 music[:,ch]+=.235*np.fft.irfft(np.fft.rfft(ir,n)*np.fft.rfft(music[:,ch],n),n)[:len(music)]
music[-S:]*=np.linspace(1,0,S)[:,None]
music=np.tanh(music*.72)
music*=.86/np.max(np.abs(music))
with wave.open(str(home/'Bach-BWV846.wav'),'wb') as f:
 f.setparams((2,2,S,len(music),'NONE',''));f.writeframes((music*32767).astype('<i2').tobytes())

