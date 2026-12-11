# Mix VO + quiet CC0 SFX for forsiga HE reel -> mix.wav (48k stereo); event times from comp phrase keys
import subprocess,numpy as np,sys
sys.argv=['x']; sys.path.insert(0,'/home/user/heb/forsiga_comp')
import comp
S_=comp.S; SR=48000; DUR=comp.DUR
SF='/home/user/heb/probe/motion/public/sfx/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
vo=load('/home/user/heb/forsiga_comp/vo.wav')
N=int(SR*DUR); mix=np.zeros(N,np.float32); mix[:min(N,len(vo))]+=vo[:N]
def db(x): return 10**(x/20)
W='whoosh-medium-soft'; PM='pop-medium-in'; PS='pop-small-in'; K='notification-failure-knock'; SW='swish-soft'; T='writing-pen-tick'
EV=[(0.1,W,-20)]
for k in ['k0','k2','g0','b0','s0','h0','d0','m0','n0','e0','r0','f0','c0','c4']: EV.append((S_(k)-0.3,W,-21))
for k,f,g in [('t0',PM,-22),('t1',K,-24),('k0',PM,-22),('k1',PS,-23),('k5',PS,-24),('k7',PS,-24),('g3',PM,-22),
              ('b0',PS,-23),('b1',PS,-23),('b2',K,-22),('b3',PS,-24),('b5',PS,-24),('s1',PM,-22),('s2',PM,-22),('s3',PS,-24),
              ('h3',PM,-22),('h5',PS,-23),('h6',PM,-22),('h7',PS,-23),('h8',SW,-22),('d1',PM,-22),('d2',PM,-22),('d4',PS,-23),
              ('d5',K,-22),('d6',PS,-24),('d8',PS,-23),('m0',T,-22),('m1',PS,-23),('m2',PS,-24),('m3',PS,-23),('m4',PS,-24),('m6',PS,-23),('m8',PS,-24),
              ('n0',PM,-22),('n1',PM,-22),('n3',PS,-23),('n4',K,-22),('e1',SW,-22),('e3',PS,-23),('e5',PM,-22),
              ('r2',PM,-22),('r4',PM,-22),('r5',K,-21),('r7',PS,-23),('f0',PS,-23),('f1',PS,-23),('f2',PS,-23),
              ('c1',PM,-22),('c2',PS,-23),('c3',PS,-23),('c4',K,-21)]:
    EV.append((S_(k),f,g))
EV.append((comp.VO_END+0.35,'sting-warm-short',-21))
cache={}
for t,f,g in EV:
    if f not in cache:
        a=load(SF+f+'.wav'); cache[f]=a/(np.abs(a).max()+1e-9)
    a=cache[f]*db(g); i=int(max(0,t)*SR); j=min(N,i+len(a)); mix[i:j]+=a[:j-i]
pk=np.abs(mix).max()
if pk>0.95: mix*=0.95/pk
print('peak',round(float(np.abs(mix).max()),3),'events',len(EV),'dur',DUR)
st=np.stack([mix,mix],1).astype(np.float32)
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le','/home/user/heb/forsiga_comp/mix.wav'],input=st.tobytes())
