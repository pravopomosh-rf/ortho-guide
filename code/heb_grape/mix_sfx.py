# Mix VO + quiet CC0 SFX for grape HE reel -> mix.wav (48k stereo)
import subprocess,numpy as np,sys
SR=48000; DUR=43.6
S='/home/user/heb/probe/motion/public/sfx/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
vo=load('/home/user/heb/grape/audio/vo.wav')
N=int(SR*DUR); mix=np.zeros(N,np.float32); mix[:min(N,len(vo))]+=vo[:N]
def db(x): return 10**(x/20)
EV=[ # time, file, gain dB (relative to file peak normalised)
 (0.10,'whoosh-medium-soft',-20),
 (3.75,'pop-small-in',-22),(4.50,'pop-small-in',-22),(5.15,'pop-small-in',-22),
 (5.85,'whoosh-medium-soft',-21),
 (8.95,'notification-failure-knock',-22),
 (11.40,'swish-soft',-19),(11.70,'pop-small-in',-23),(13.85,'pop-small-in',-23),
 (16.35,'whoosh-medium-soft',-23),(18.85,'writing-pen-tick',-22),
 (21.65,'swish-soft',-21),(23.65,'whoosh-medium-soft',-21),
 (27.60,'whoosh-medium-soft',-22),
 (29.55,'pop-medium-in',-22),(30.05,'pop-medium-in',-22),(30.67,'pop-medium-in',-22),(31.45,'pop-medium-in',-22),
 (32.90,'pop-small-in',-23),(34.65,'pop-small-in',-23),
 (38.40,'sting-warm-short',-21),
 (41.10,'pop-medium-in',-22),(42.20,'pop-medium-in',-22),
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
