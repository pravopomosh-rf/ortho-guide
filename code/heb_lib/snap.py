import subprocess,re,sys
def silences(wav,db=-38,d=0.10):
    o=subprocess.run(['ffmpeg','-i',wav,'-af',f'silencedetect=n={db}dB:d={d}','-f','null','-'],capture_output=True,text=True).stderr
    s=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',o)]; e=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',o)]
    return list(zip(s,e))
def snap(rows,wav,win=0.7):
    sil=silences(wav); out=[list(r) for r in rows]
    # first start: end of leading silence
    if sil and sil[0][0]<0.05: out[0][0]=sil[0][1]
    for i in range(len(out)-1):
        mid=(out[i][1]+out[i+1][0])/2
        best=min(sil,key=lambda s:abs((s[0]+s[1])/2-mid)) if sil else None
        if best and abs((best[0]+best[1])/2-mid)<win:
            out[i][1]=best[0]; out[i+1][0]=best[1]
    # last end: start of trailing silence
    if sil and sil[-1][1]>=out[-1][1]-0.3: out[-1][1]=sil[-1][0]
    return [(round(a,2),round(b,2),t) for a,b,t in out]
