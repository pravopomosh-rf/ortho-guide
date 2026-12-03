import json,os,sys
cards=json.load(open('/tmp/claude-0/w/photo/pjv_cards.json'))
txt=json.load(open('/tmp/claude-0/w/photo/pjv_txt.json')); txt.update(json.load(open('/tmp/claude-0/w/photo/pjv_PJ04_v2.json')))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
c=lambda k: cards[k][L]
D='/tmp/claude-0/w/photo/pjv'
def P(*ns):
  for n in ns:
    if os.path.exists(f'{D}/{n}.jpg'): return f'{D}/{n}.jpg'
  return f'{D}/P2.jpg'
A=lambda n: f'/tmp/claude-0/w/aud/pjv/{L}/{n}.opus'
sc=[
 dict(id='PJ01',photo=P('P1'),title=c('t1'),bullets=[c('j_01'),c('j_02'),c('j_03')]),
 dict(id='PJ02',photo=P('P2'),title=c('t2'),bullets=[c('j_p1'),c('j_p2'),c('j_p3'),c('j_p4')],zoom='out'),
 dict(id='PJ03',photo=P('P3'),title=c('t3'),bullets=[c('j_b1'),c('j_b2')],cardpos='top'),
 dict(id='PJ04',photo=P('P4'),title=c('t4'),bullets=[c('j_n1'),c('j_n2'),c('j_n3'),c('j_n4')]),
 dict(id='PJ05',photo=P('P5','P4'),title=c('t5'),bullets=[c('j_f1'),c('j_f2'),c('j_f3')],zoom='out'),
 dict(id='PJ06',photo=P('P6','P1'),title=c('t6'),bullets=[c('j_g1'),'!'+c('j_g2')]),
 dict(id='PJ07',photo=P('P7'),title=c('t7'),bullets=[c('j_c1'),c('j_c2')],cardpos='top'),
 dict(id='PJ08',photo=P('P8'),title=c('t8'),bullets=[c('j_l1'),c('j_l2'),c('j_l3')],cardpos='top'),
 dict(id='PJ09',photo=P('P9'),title=c('t9'),bullets=[c('j_x1'),c('j_x2'),c('j_x3')],cardpos='top'),
 dict(id='PJ10',photo=P('P10'),title=c('t10'),bullets=[c('j_t1'),c('j_t2'),c('j_t3')],cardpos='top'),
 dict(id='PJ11',photo=P('P11'),title=c('t11'),bullets=[c('j_m1'),c('j_m2'),c('j_m3')],cardpos='top',zoom='out'),
]
for s in sc:
  s['audio']=A(s['id']); s['text']=txt[f"{L}_{s['id']}"]
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={'пятнадцать-двадцать минут':'15–20 минут','сорока восьми часов':'48 часов','от нуля до десяти':'от 0 до 10'},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
