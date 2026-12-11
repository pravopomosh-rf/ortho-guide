import json,subprocess,sys
H='/home/user/heb/forsiga/he/'
PARTS=[('P1.wav','P1'),('P2v2.wav','P2'),('P3t3.wav','P3'),('P4.wav','P4'),(sys.argv[1] if len(sys.argv)>1 else 'P5.wav','P5')]
LEAD,GAP=0.25,0.45
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
times={}; t=LEAD; lst=open('/tmp/vo_lst.txt','w')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t',str(LEAD),'/tmp/lead.wav'])
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t',str(GAP),'/tmp/gap2.wav'])
lst.write("file '/tmp/lead.wav'\n")
for i,(f,p) in enumerate(PARTS):
    tj=json.load(open(f'tim/{p}.json'))
    for k,(a,b) in tj.items(): times[k]=[round(a+t,2),round(b+t,2)]
    lst.write(f"file '{H}{f}'\n")
    t+=dur(H+f)
    if i<len(PARTS)-1: lst.write("file '/tmp/gap2.wav'\n"); t+=GAP
lst.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/vo_lst.txt','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-ac','1','vo.wav'])
json.dump(times,open('times.json','w'),ensure_ascii=False)
print('vo',round(dur('vo.wav'),2),'phrases',len(times))
