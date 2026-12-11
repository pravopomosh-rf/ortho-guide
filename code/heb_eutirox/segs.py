import json,subprocess
H=json.load(open('he_times.json')); R=json.load(open('ru_times.json'))
def dur(w): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',w],capture_output=True,text=True).stdout)
P=['P1','P2','P3','P4']; GAP=0.45; LEAD=0.15
off={};t=LEAD
for p in P: off[p]=t; t+=dur(f'/home/user/heb/eu_he/vo/{p}.wav')+GAP
n=len(R)
hs=[H[str(k)][1]+off[H[str(k)][0]] for k in range(n)]
he=[H[str(k)][2]+off[H[str(k)][0]] for k in range(n)]
rs=[a for a,b in R]; re_=[b for a,b in R]
SRC=106.6
OUT=he[-1]+(SRC-re_[-1])
segs=[]
for k in range(n):
    o0=0 if k==0 else hs[k]-0.12; o1=(hs[k+1]-0.12) if k<n-1 else OUT
    s0=0 if k==0 else rs[k]-0.12; s1=(rs[k+1]-0.12) if k<n-1 else SRC
    segs.append([round(o0,3),round(o1,3),round(s0,3),round(s1,3)])
json.dump({'segs':segs,'off':off,'dur':OUT,'hs':hs,'he':he},open('segs.json','w'))
for k,s in enumerate(segs): print(k,s,round((s[3]-s[2])/(s[1]-s[0]),2))
print('OUT',OUT,off)
