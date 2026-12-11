# Mix VO + quiet CC0 SFX for plesen HE reel -> mix.wav (48k stereo)
import subprocess,numpy as np,sys
SR=48000; DUR=62.65
S='/home/user/heb/probe/motion/public/sfx/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
vo=load('/home/user/heb/plesen/audio/vo.wav')
N=int(SR*DUR); mix=np.zeros(N,np.float32); mix[:min(N,len(vo))]+=vo[:N]
def db(x): return 10**(x/20)
EV=[ # time, file, gain dB (relative to file peak normalised)
 (0.10,'whoosh-medium-soft',-20),
 (2.40,'swish-soft',-21),(4.55,'notification-failure-knock',-22),
 (5.35,'whoosh-medium-soft',-21),
 (7.90,'pop-medium-in',-22),(9.45,'pop-small-in',-23),(12.60,'pop-small-in',-23),(15.35,'pop-small-in',-23),(18.00,'pop-small-in',-23),
 (19.25,'whoosh-medium-soft',-21),
 (20.65,'pop-small-in',-23),(21.75,'pop-small-in',-23),(22.45,'pop-small-in',-23),(23.30,'pop-small-in',-23),(24.40,'pop-small-in',-23),(25.05,'pop-small-in',-23),
 (26.00,'swish-soft',-21),
 (29.05,'whoosh-medium-soft',-21),(29.60,'pop-medium-in',-22),(32.60,'pop-medium-in',-22),
 (34.70,'whoosh-medium-soft',-21),(35.40,'notification-failure-knock',-22),(36.90,'swish-soft',-20),
 (38.85,'whoosh-medium-soft',-21),
 (40.34,'writing-pen-tick',-22),(42.85,'writing-pen-tick',-22),(43.80,'writing-pen-tick',-22),(44.30,'writing-pen-tick',-22),
 (44.90,'swish-soft',-21),
 (46.65,'whoosh-medium-soft',-21),(47.20,'writing-pen-tick',-23),(48.60,'pop-small-in',-23),(49.20,'pop-small-in',-23),(50.50,'swish-soft',-20),
 (52.65,'whoosh-medium-soft',-21),(53.70,'notification-failure-knock',-22),(55.50,'pop-medium-in',-22),
 (58.35,'sting-warm-short',-21),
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
