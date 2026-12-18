from pathlib import Path
import sys,wave
from fractions import Fraction
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r/'video_lib'))
import av,numpy as np
from PIL import Image
outdir=r.parent/'outputs';outdir.mkdir(exist_ok=True)
dst=outdir/'山水桂电-花江校区-实景校正版.mp4'
with wave.open(str(r/'Bach-BWV846.wav')) as src:
 hz=src.getframerate()
 y=np.frombuffer(src.readframes(src.getnframes()),dtype='<i2').reshape(-1,2).astype('f4')*(.565/32768)
assert len(y)==80*hz
with av.open(str(r/'raw18.mp4')) as src, av.open(str(dst),'w',options={'movflags':'+faststart'}) as out:
 out.metadata['title']='山水桂电 · 桂林电子科技大学花江校区'
 out.metadata['comment']='J. S. Bach | Das Wohltemperierte Klavier I, Prelude in C major, BWV 846 | Synthesized piano'
 v=src.streams.video[0]
 vo=out.add_stream_from_template(v)
 ao=out.add_stream('aac',rate=hz);ao.codec_context.layout='stereo';ao.codec_context.bit_rate=224000
 def emit(p):
  a=av.AudioFrame.from_ndarray(y[p:p+1024].T.copy(),format='fltp',layout='stereo');a.pts=p;a.time_base=Fraction(1,hz);a.sample_rate=hz
  for f in ao.encode(a):out.mux(f)
 k=0
 for packet in src.demux(v):
  if packet.dts is None:continue
  while k/hz<packet.dts*packet.time_base and k<len(y):emit(k);k+=1024
  packet.stream=vo;out.mux(packet)
 while k<len(y):emit(k);k+=1024
 for f in ao.encode():out.mux(f)
with av.open(str(dst)) as a:
 v=a.streams.video[0];print('video',v.average_rate,v.frames,a.duration,len(a.streams.audio))
 assert v.frames==1920 and abs(a.duration-80000000)<50000
 n=0;grid=Image.new('RGB',(1544,1748),'#fbfaf8')
 details=Image.new('RGB',(1606,1362),'#fbfaf8')
 keys=[0,6,7,8,13,14]
 lengths=np.load(r/'campus18.npz')['lengths']
 mids=list(np.cumsum(lengths)-lengths//2)
 pics=[]
 for frame in a.decode(video=0):
  assert abs(frame.time-n/24)<.001
  if n in mids:
   j=mids.index(n);full=frame.to_image()
   if j in keys:
    k=keys.index(j)
    details.paste(full.resize((800,450),Image.Resampling.LANCZOS),((k%2)*806,(k//2)*456))
    full.save(r/('still%02d.jpg'%j),quality=95)
   im=full.resize((512,288),Image.Resampling.LANCZOS)
   grid.paste(im,((j%3)*516,(j//3)*292))
  n+=1
 grid.save(outdir/'花江校区-全片18镜.jpg',quality=95)
 details.save(outdir/'花江校区-细节预览.jpg',quality=95)
 print(n,'frames',v.codec_context.width,v.codec_context.height);assert n==1920
with av.open(str(dst)) as a:
 snd=np.concatenate([f.to_ndarray() for f in a.decode(audio=0)],axis=1).T
 peak=abs(snd).max()
 print('sound',a.streams.audio[0].codec_context.name,peak,snd.shape,20*np.log10(np.sqrt((snd**2).mean())),np.corrcoef(snd[:len(y),0],y[:,0])[0,1])
 assert len(y)<=len(snd)<len(y)+1025 and peak<1 and np.corrcoef(snd[:len(y),0],y[:,0])[0,1]>.94

