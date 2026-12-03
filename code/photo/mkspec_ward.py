import json,os,sys,math
cards=json.load(open('/tmp/claude-0/w/photo/ward_cards.json'))
txt=json.load(open('/tmp/claude-0/w/photo/ward_txt.json'))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
D='/tmp/claude-0/w/photo/ward'
FB={'W5':'W1','W9':'W1','W8':'W2','W11':'W12','W13':'W7','W14':'W12','W3':'W1','W4':'W1','W6':'W2','W7':'W2','W10':'W1','W12':'W1'}
def P(n):
  while n and not os.path.exists(f'{D}/{n}.jpg'): n=FB.get(n)
  return f'{D}/{n}.jpg' if n else f'{D}/W1.jpg'
sc=[]
for i in range(1,15):
  k=f'R{i:02d}'; c=cards[k][L]; t=c[0]; b=c[1:]
  s=dict(id=k,photo=P(f'W{i}'),title=t,audio=f'/tmp/claude-0/w/aud/ward/{L}/{k}.opus',text=txt[f'{L}_{k}'],cardpos='top')
  if len(b)>4:
    h=math.ceil(len(b)/2); s['pages']=[b[:h],b[h:]]
  else: s['bullets']=b
  if k in('R03','R05','R08','R10'): pass
  sc.append(s)
sc[-1]['cardpos']='bottom'; sc[12]['cardpos']='bottom'
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={'сто один':'101'},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
