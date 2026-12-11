# Mix VO + quiet CC0 SFX for rabies HE reel -> mix.wav (48k stereo)
import subprocess,numpy as np,sys
SR=48000; DUR=52.6
S='/home/user/heb/probe/motion/public/sfx/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
vo=load('/home/user/heb/rabies/audio/vo.wav')
N=int(SR*DUR); mix=np.zeros(N,np.float32); mix[:min(N,len(vo))]+=vo[:N]
def db(x): return 10**(x/20)
EV=[ # time, file, gain dB
 (0.10,'whoosh-medium-soft',-20),(1.7,'notification-failure-knock',-23),
 (3.75,'whoosh-medium-soft',-21),(4.1,'pop-medium-in',-22),(5.2,'pop-small-in',-23),(5.6,'pop-small-in',-23),
 (6.80,'whoosh-medium-soft',-21),(7.0,'pop-small-in',-24),(7.6,'pop-medium-in',-22),(8.6,'pop-medium-in',-22),(9.55,'pop-medium-in',-22),(10.05,'pop-medium-in',-22),
 (10.75,'whoosh-medium-soft',-21),(11.0,'pop-small-in',-23),(11.65,'pop-small-in',-23),(12.9,'pop-small-in',-23),(14.3,'pop-small-in',-23),
 (15.55,'whoosh-medium-soft',-21),(15.8,'pop-small-in',-23),(17.6,'swish-soft',-22),(17.75,'pop-small-in',-24),(19.4,'pop-medium-in',-22),
 (20.45,'whoosh-medium-soft',-21),(21.2,'pop-medium-in',-22),(22.1,'writing-pen-tick',-22),(23.5,'pop-small-in',-23),
 (24.45,'whoosh-medium-soft',-21),(24.9,'pop-small-in',-23),(26.8,'pop-small-in',-23),(28.0,'pop-small-in',-23),(30.45,'notification-failure-knock',-21),
 (33.0,'whoosh-medium-soft',-21),(34.85,'pop-small-in',-23),(35.9,'pop-small-in',-23),(36.95,'swish-soft',-22),(37.0,'pop-medium-in',-22),(39.0,'pop-medium-in',-22),
 (40.25,'whoosh-medium-soft',-21),(41.2,'pop-medium-in',-22),(42.4,'pop-medium-in',-22),(43.5,'notification-failure-knock',-22),
 (44.65,'whoosh-medium-soft',-21),(46.1,'pop-medium-in',-22),(47.3,'pop-medium-in',-22),
 (48.75,'sting-warm-short',-21),
]

cache={}
for t,f,g in EV:
    if f not in cache:
        a=load(S+f+'.wav'); cache[f]=a/(np.abs(a).max()+1e-9)
    a=cache[f]*db(g); i=int(t*SR); j=min(N,i+len(a)); mix[i:j]+=a[:j-i]
pk=np.abs(mix).max(); 
if pk>0.95: mix*=0.95/pk
print('peak',round(float(np.abs(mix).max()),3),'events',len(EV))
st=np.stack([mix,mix],1).astype(np.float32)
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le','mix.wav'],input=st.tobytes())
