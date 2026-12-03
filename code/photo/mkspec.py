import json,os,sys
cards=json.load(open('/tmp/claude-0/w/photo/swell_cards.json'))
txt=json.load(open('/tmp/claude-0/w/photo/swell_txt.json'))
L=sys.argv[2] if len(sys.argv)>2 else 'ru'
c=lambda k: cards[k][L]
P=lambda n: f'/tmp/claude-0/w/photo/swell/{n}.jpg' if os.path.exists(f'/tmp/claude-0/w/photo/swell/{n}.jpg') else '/tmp/claude-0/w/photo/swell/S1.jpg'
A=lambda n: f'/tmp/claude-0/w/aud/swell/{L}/{n}.opus'
sc=[
 dict(id='E01',photo=P('S1'),title=c('t1'),bullets=[c('s_01')]),
 dict(id='E02',photo=P('S1'),title=c('t1'),bullets=[c('s_02'),c('s_03'),c('s_04')],zoom='out',cardpos='top'),
 dict(id='E03',photo=P('S3'),cardpos='top',title=c('t3'),bullets=[c('s_e1'),c('s_e2'),c('s_e3')]),
 dict(id='E04',photo=P('S4'),cardpos='top',title=c('t4'),bullets=[c('s_c1'),c('s_c2'),c('s_c3')]),
 dict(id='E05',photo=P('S4'),cardpos='top',title=c('t5'),bullets=[c('s_q1'),c('s_q2'),c('s_q3')],zoom='out'),
 dict(id='E06',photo=P('S5'),title=c('t6'),bullets=[c('s_p1'),c('s_p2'),c('s_p3')]),
 dict(id='E07',photo=P('S6'),cardpos='top',title=c('t7'),bullets=[c('s_a1'),c('s_a2'),c('s_a3')]),
 dict(id='E08',photo=P('S8'),cardpos='top',red=True,at=[0,0.12,0.3,0.6,0.87,0.92,0.95],title=c('t8'),pages=[[c('s_u1'),'!'+c('s_er'),c('s_u2')+'; '+c('s_u3'),'!'+c('s_doc')],[c('s_u4'),c('s_u5'),'!'+c('t8b')]]),
 dict(id='E09',photo=P('S7'),title=c('t9'),bullets=[],zoom='out'),
]
for s in sc:
  s['audio']=A(s['id']); s['text']=txt[f"{L}_{s['id']}"]
json.dump(dict(rtl=L in('he','ar'),wm='',subfix={'звоните сто один':'звоните 101','сто один':'101','пятнадцать–двадцать минут':'15–20 минут'},scenes=sc),open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
