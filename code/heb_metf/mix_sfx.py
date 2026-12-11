# Mix VO + quiet CC0 SFX for metformin HE reel -> mix.wav (48k stereo)
import subprocess,numpy as np,sys
SR=48000; DUR=71.19
S='/home/user/heb/probe/motion/public/sfx/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
vo=load('/home/user/heb/metf/audio/vo.wav')
N=int(SR*DUR); mix=np.zeros(N,np.float32); mix[:min(N,len(vo))]+=vo[:N]
def db(x): return 10**(x/20)
EV=[ # time, file, gain dB
 (0.10,'whoosh-medium-soft',-20),(1.9,'pop-small-in',-24),(2.15,'pop-small-in',-24),(2.4,'pop-small-in',-24),(3.46,'pop-small-in',-23),(3.9,'pop-small-in',-23),
 (4.90,'whoosh-medium-soft',-21),(5.60,'pop-small-in',-23),(7.20,'pop-small-in',-23),(8.98,'pop-small-in',-23),
 (10.90,'whoosh-medium-soft',-21),(13.90,'swish-soft',-21),(15.20,'notification-failure-knock',-22),
 (16.90,'whoosh-medium-soft',-21),(17.60,'pop-medium-in',-22),(18.20,'pop-medium-in',-22),(19.50,'swish-soft',-22),(19.90,'pop-small-in',-23),(21.00,'pop-small-in',-23),
 (22.90,'whoosh-medium-soft',-21),(24.40,'pop-medium-in',-22),(25.10,'notification-failure-knock',-22),
 (26.95,'swish-soft',-21),(27.10,'pop-small-in',-23),(28.50,'pop-small-in',-23),
 (31.30,'whoosh-medium-soft',-21),(34.40,'pop-medium-in',-21),
 (35.60,'whoosh-medium-soft',-21),(36.80,'pop-small-in',-23),(38.81,'pop-small-in',-23),(39.99,'pop-small-in',-23),(41.19,'pop-small-in',-23),(42.16,'pop-small-in',-23),(43.15,'pop-small-in',-23),
 (46.20,'notification-failure-knock',-22),
 (48.00,'whoosh-medium-soft',-21),(51.00,'pop-medium-in',-22),(52.10,'pop-medium-in',-22),(53.90,'pop-small-in',-23),(54.80,'pop-small-in',-23),
 (56.30,'whoosh-medium-soft',-21),(57.70,'notification-failure-knock',-22),(59.30,'writing-pen-tick',-22),(61.40,'writing-pen-tick',-22),
 (62.90,'sting-warm-short',-21),
 (65.50,'whoosh-medium-soft',-21),(67.04,'pop-medium-in',-22),(67.76,'pop-medium-in',-22),(68.30,'pop-medium-in',-22),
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
