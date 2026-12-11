import sys,json
sys.path.insert(0,'/home/user/heb/lib'); sys.path.insert(0,'.')
from snap import silences
def snap(rows,wav,win=0.35):
    raw=silences(wav); sil=[]
    for a,b in raw:
        if sil and a-sil[-1][1]<0.15: sil[-1]=(sil[-1][0],b)
        else: sil.append((a,b))
    sil=[s for s in sil if s[1]-s[0]>=0.18 or s[0]<0.05]
    out=[list(r) for r in rows]
    if sil and sil[0][0]<0.05: out[0][0]=sil[0][1]
    for i in range(len(out)-1):
        mid=(out[i][1]+out[i+1][0])/2
        best=min(sil,key=lambda s:abs((s[0]+s[1])/2-mid)) if sil else None
        if best and abs((best[0]+best[1])/2-mid)<win:
            out[i][1]=best[0]; out[i+1][0]=best[1]
    if sil and sil[-1][1]>=out[-1][1]-0.3: out[-1][1]=sil[-1][0]
    return [(round(a,2),round(b,2),t) for a,b,t in out]
import comp
wav,g,tf=sys.argv[1],sys.argv[2],sys.argv[3]
ks=[(k,s) for k,s in comp.PH if k[0] in g]
rows=[]
for line in open(tf):
    p=[x.strip() for x in line.split('|')]
    if len(p)==3 and p[0].isdigit(): rows.append((float(p[1]),float(p[2])))
assert len(rows)==len(ks),(len(rows),len(ks))
out=snap([(a,b,k) for (a,b),(k,s) in zip(rows,ks)],wav)
for (a,b,k),(_,s) in zip(out,ks): print(k,a,b,round(b-a,2),s)
json.dump({k:[a,b] for a,b,k in out},open(tf.replace('.txt','.json'),'w'))
