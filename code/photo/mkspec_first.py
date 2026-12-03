import json,os,sys,math
cards=json.load(open('/tmp/claude-0/w/photo/first_cards.json'))
txt=json.load(open('/tmp/claude-0/w/photo/first_txt.json'))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
D='/tmp/claude-0/w/photo/first'
def P(n):
  if n=='F9': return '/tmp/claude-0/w/photo/press/R11.jpg'
  return f'{D}/{n}.jpg' if os.path.exists(f'{D}/{n}.jpg') else f'{D}/F2.jpg'
sc=[]
for i in range(1,10):
  k=f'F{i:02d}'; c=cards[k][L]; t=c[0]; b=c[1:]
  s=dict(id=k,photo=P(f'F{i}'),title=t,audio=f'/tmp/claude-0/w/aud/first/{L}/{k}.opus',text=txt[f'{L}_{k}'],cardpos='top')
  if len(b)>4:
    h=math.ceil(len(b)/2); s['pages']=[b[:h],b[h:]]
  else: s['bullets']=b
  if k=='F08': s['red']=True
  sc.append(s)
sc[-1]['cardpos']='bottom'
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={'сто один':'101'},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
