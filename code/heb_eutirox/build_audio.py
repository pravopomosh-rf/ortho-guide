import json,numpy as np,subprocess,soundfile as sf
SR=48000
d=json.load(open('segs.json')); dur=d['dur']; segs=d['segs']
def rd(p):
    a=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(a,np.float32)
N=int(dur*SR)+SR; vo=np.zeros(N,np.float32)
for k,o in d['off'].items():
    a=rd(f'/home/user/heb/eu_he/vo/{k}.wav'); i=int(o*SR); vo[i:i+len(a)]+=a[:N-i]
# soft ambient pad
t=np.arange(N)/SR
ch=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
pad=np.zeros(N,np.float32); L=8.0
for ci in range(int(dur/L)+2):
    notes=ch[ci%4]; s=int(ci*L*SR); e=min(N,int((ci+1)*L*SR)+SR)
    if s>=N: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/1.5)*np.minimum(1,np.maximum(0,(L+1-tt))/1.5)
    for n in notes+[notes[0]-12]:
        f=440*2**((n-69)/12)
        pad[s:e]+=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5))*env*0.12
pad*=0.5+0.5*np.sin(2*np.pi*t/23)**2
pad=np.convolve(pad,np.ones(64)/64,'same').astype(np.float32)
pad*=10**(-30/20)/max(1e-6,np.sqrt(np.mean(pad**2)))
fade=np.minimum(1,t/2)*np.minimum(1,np.maximum(0,dur-t)/2.5); pad*=fade
# whooshes at chapter cuts (src->out inverse)
def o_of(s):
    for o0,o1,s0,s1 in segs:
        if s0<=s<=s1: return o0+(s-s0)/(s1-s0)*(o1-o0) if s1>s0 else o0
cuts=[9.55,19.35,28.95,40.0,48.35,57.75,66.75,76.75,88.8,96.7]
wh=rd('/home/user/heb/probe/motion/public/sfx/whoosh-medium-soft.wav')*10**(-14/20)
sfx=np.zeros(N,np.float32)
for c in cuts:
    o=o_of(c)
    if o is None: continue
    i=max(0,int((o-0.25)*SR)); sfx[i:i+len(wh)]+=wh[:N-i]
mix=vo+pad+sfx
mix=mix[:int(dur*SR)]
pk=np.max(np.abs(mix)); mix=mix/pk*0.89 if pk>0.89 else mix
sf.write('vo_mix.wav',mix,SR)
print('ok',len(mix)/SR,pk)
