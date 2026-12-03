import json,os,sys,math
cards=json.load(open('/tmp/claude-0/w/photo/falls_cards.json'))
txt=json.load(open('/tmp/claude-0/w/photo/falls_txt.json'))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
D='/tmp/claude-0/w/photo/falls'
def P(n):
  pass
  return f'{D}/{n}.jpg' if os.path.exists(f'{D}/{n}.jpg') else f'{D}/Q3.jpg'
sc=[]
for i in range(1,12):
  k=f'Q{i:02d}'; c=cards[k][L]; t=c[0]; b=c[1:]
  s=dict(id=k,photo=P(f'Q{i}'),title=t,audio=f'/tmp/claude-0/w/aud/falls/{L}/{k}.opus',text=txt[f'{L}_{k}'],cardpos='top')
  if len(b)>4:
    h=math.ceil(len(b)/2); s['pages']=[b[:h],b[h:]]
  else: s['bullets']=b
  if k=='Q10': s['red']=True
  sc.append(s)
sc[-1]['cardpos']='bottom'; sc[7]['cardpos']='bottom'; sc[8]['cardpos']='bottom'; sc[9]['cardpos']='bottom'
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={'сто один':'101'},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
