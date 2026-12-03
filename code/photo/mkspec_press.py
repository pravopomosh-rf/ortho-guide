import json,os,sys
cards=json.load(open('/tmp/claude-0/w/photo/press_cards_v2_x.json'))
txt=json.load(open('/tmp/claude-0/w/photo/press_x.json'))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
c=lambda k: cards[k][L]
D='/tmp/claude-0/w/photo/press'
def P(*ns):
  for n in ns:
    if os.path.exists(f'{D}/{n}.jpg'): return f'{D}/{n}.jpg'
  return f'{D}/R1.jpg'
A=lambda n: f'/tmp/claude-0/w/aud/press/{L}/{n}.opus'
sc=[
 dict(id='R01',photo=P('R1'),title=c('t1'),bullets=[c('p_01'),c('p_02')]),
 dict(id='R02',photo=P('R2'),title=c('t2'),bullets=[c('p_w1'),c('p_w2'),c('p_w3'),c('p_w4')],cardpos='top',zoom='out'),
 dict(id='R03',photo=P('R3','R1'),title=c('t3'),bullets=[c('p_r1'),c('p_r2'),c('p_r3'),c('p_r4'),c('p_r5')],cardpos='top'),
 dict(id='R04',photo=P('R4','R1'),title=c('t4'),bullets=[c('p_s1'),c('p_s2'),c('p_s3'),'!'+c('p_s4')],cardpos='top',zoom='out'),
 dict(id='R05',photo=P('R5'),title=c('t5'),bullets=[c('p_m1'),c('p_m2'),c('p_m3')],cardpos='top'),
 dict(id='R06',photo=P('R6'),title=c('t6'),bullets=[c('p_h1'),c('p_h2')],cardpos='top',zoom='out'),
 dict(id='R07',photo=P('R7','R5'),title=c('t7'),bullets=[c('p_k1'),c('p_k2'),c('p_k3'),c('p_k4')],cardpos='top'),
 dict(id='R08',photo=P('R8'),title=c('t8'),bullets=[c('p_f1'),c('p_f2')],zoom='out'),
 dict(id='R09',photo=P('R9','R6'),title=c('t9'),bullets=[c('p_t1'),c('p_t2'),c('p_t3')],cardpos='top'),
 dict(id='R10',photo=P('R10','R4'),red=True,title=c('t10'),bullets=[c('p_d1'),'!'+c('p_d2')],cardpos='top',zoom='out'),
 dict(id='R11',photo=P('R11','R8'),title=c('t11'),bullets=[]),
]
for s in sc:
  s['audio']=A(s['id']); s['text']=txt[f"{L}_{s['id']}"]
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
