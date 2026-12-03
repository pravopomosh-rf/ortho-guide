import json,os,sys
cards=json.load(open('/tmp/claude-0/w/photo/thrhome_cards.json'))
txt=json.load(open('/tmp/claude-0/w/photo/thrhome_txt.json'))
cap=json.load(open('/tmp/claude-0/w/photo/thrhome_gpt.json'))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
D='/tmp/claude-0/w/photo'
def P(*ns):
  for n in ns:
    for d in ('thrhome','swell'):
      if os.path.exists(f'{D}/{d}/{n}.jpg'): return f'{D}/{d}/{n}.jpg'
  return f'{D}/swell/S1.jpg'
photos={1:P('H1','S6'),2:P('H2','S6'),3:P('H3'),4:P('H3'),5:P('H5'),6:P('H6'),7:P('H7'),8:P('H8'),9:P('H9'),10:P('H10','S3'),11:P('S8'),12:P('H12','S7')}
pos={2:'top',3:'top',4:'top',7:'top',8:'top',9:'top',10:'top',11:'top'}
sc=[]
for i in range(1,13):
  k='TH%02d'%i
  b=cards[k][L]
  if i==1: title=b[0]; b=b[1:]
  else: title=cap.get(f'cap_{L}_{k}') or ''
  s=dict(id=k,photo=photos[i],title=title,bullets=b,audio=f'/tmp/claude-0/w/aud/thrhome/{L}/{k}.opus',text=txt[f'{L}_{k}'])
  if i in pos: s['cardpos']=pos[i]
  if i==11: s['red']=True; s['bullets']=[b[0],b[1],'!'+b[2]]; s['at']=[0,0.45,0.8]
  if i%2==0: s['zoom']='out'
  if i==9: s['photo2']=P('H10'); s['p2at']=0.68
  sc.append(s)
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={'сорок пять — пятьдесят сантиметров':'45–50 сантиметров','девяноста градусов':'90 градусов','десять сантиметров':'10 сантиметров','сто один':'101'},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
