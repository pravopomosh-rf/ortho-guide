// Kinematics «Лестница с тростью» по утверждённой методике (06.11):
// ВВЕРХ: 1) здоровая → 2) оперированная ВМЕСТЕ с тростью. ВНИЗ: 1) трость → 2) оперированная → 3) здоровая. По одной ступени.
// Оперированная — ЛЕВАЯ нога. Вверх (лицом к +x): трость в ПРАВОЙ руке, левая рука на перилах (дальняя сторона, z<0).
// Вниз (лицом к −x): те же перила теперь справа → правая рука на перилах, трость в ЛЕВОЙ руке.
(function(){
const H=0.17,R=0.30,TH=0.44,SH=0.43,ANK=0.08,UA=0.30,FA=0.28,STAND=0.90,NTOP=4;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,seg=(t,a,b)=>clamp((t-a)/(b-a),0,1);
const ss=t=>t*t*(3-2*t),eio=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,s5=t=>t*t*t*(t*(t*6-15)+10);
// ---- timeline (seconds); filled by setTimeline() from CUES timing ----
let TL=null;
function setTimeline(o){TL=o;}
// moves: {a:'h'|'o'|'c'|'oc', t0,t1, dir:+1 up / -1 down}
function moves(){return TL.moves;}
function ik(a,b,l1,l2,bend){let dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy);const dm=Math.min(d,l1+l2-1e-4),ca=clamp((l1*l1+dm*dm-l2*l2)/(2*l1*dm),-1,1);const ang=Math.atan2(dy,dx)+bend*Math.acos(ca);return[a[0]+l1*Math.cos(ang),a[1]+l1*Math.sin(ang)];}
function arc(p0,p1,s,lift){const x=lerp(p0[0],p1[0],eio(seg(s,.10,1)));const y=lerp(p0[1],p1[1],s5(seg(s,0,.8)))+Math.sin(Math.PI*s)*lift;return[x,y];}
// foot ankle point on level k for facing f (+1 up-facing, -1 down-facing)
const ank=(k,f)=>f>0?[k*R+0.11,k*H+ANK]:[(k+1)*R-0.11,k*H+ANK];
const tipAt=(k,f)=>f>0?[k*R+0.27,k*H]:[(k+1)*R-0.27,k*H];
function state(t){
  // returns levels (continuous info) of h,o,c and active move
  const ph=t<TL.switchT?'up':'down', f=ph==='up'?1:-1;
  let L={h:ph==='up'?0:NTOP,o:ph==='up'?0:NTOP,c:ph==='up'?0:NTOP}, act=null;
  for(const m of TL.moves){ if((m.dir>0)!==(ph==='up'))continue;
    const keys=m.a==='oc'?['o','c']:[m.a];
    if(t>=m.t1){keys.forEach(k=>L[k]+=m.dir);} else if(t>m.t0){act={m,keys,s:(t-m.t0)/(m.t1-m.t0)};}
  }
  return {ph,f,L,act};
}
function pose(t){
  const S=state(t),f=S.f,L=S.L,act=S.act;
  const pos=k=>{const from=L[k];if(act&&act.keys.includes(k)){return {from,to:from+act.m.dir,s:act.s};}return {from,to:from,s:0};};
  const P=k=>{const p=pos(k);if(p.s===0)return ank(p.from,f);return arc(ank(p.from,f),ank(p.to,f),p.s,f>0?0.10:0.06);};
  let hf=P('h'),of=P('o');
  // cane tip
  const pc=pos('c');let tip=pc.s===0?tipAt(pc.from,f):arc(tipAt(pc.from,f),tipAt(pc.to,f),pc.s,0.07);
  // hip: from stance state; during move interpolate between before/after states
  const hipOf=(lh,lo)=>{const lo_=Math.min(lh,lo),hi_=Math.max(lh,lo);const x=(ank(lh,f)[0]+ank(lo,f)[0])/2+0.02*f;return[x,lo_*H+STAND-(hi_>lo_?0.03:0)];};
  let lh=L.h,lo=L.o,hip=hipOf(lh,lo);
  if(act&&(act.keys.includes('h')||act.keys.includes('o'))){
    const nh=lh+(act.keys.includes('h')?act.m.dir:0),no=lo+(act.keys.includes('o')?act.m.dir:0);
    const A=hipOf(lh,lo),B=hipOf(nh,no);const u=eio(seg(act.s,.05,.95));
    hip=[lerp(A[0],B[0],u),lerp(A[1],B[1],u)];
    if(act.m.dir<0)hip[1]-=0.10*Math.sin(Math.PI*act.s); // stance knee bends when stepping down
  }
  // clamp legs (no floating): if foot unreachable, lower hip
  for(const ft of [hf,of]){const d=Math.hypot(ft[0]-hip[0],ft[1]-hip[1]),Lm=TH+SH-0.01;if(d>Lm){const dx=ft[0]-hip[0];const need=Math.sqrt(Math.max(Lm*Lm-dx*dx,0));hip[1]=ft[1]+need;}}
  const lean=(f>0?0.12:0.05)+0.04*(act?Math.sin(Math.PI*act.s):0);
  const sh=[hip[0]+f*Math.sin(lean)*0.50,hip[1]+Math.cos(lean)*0.50];
  const neck=[hip[0]+f*Math.sin(lean)*0.56,hip[1]+Math.cos(lean)*0.56];
  const head=[neck[0]+0.03*f,neck[1]+0.13];
  const caneAng=(hip[0]-tip[0])*0.12;
  const grip=[tip[0]+Math.sin(caneAng)*0.84,tip[1]+Math.cos(caneAng)*0.84];
  const railY=x=>x*H/R+0.90;
  const gx=sh[0]+0.22*f;const rh=[gx,Math.max(railY(Math.min(Math.max(gx,0),NTOP*R+R)),0.9)];
  const knee=(h,ft)=>ik(h,ft,TH,SH,f>0?1:-1), elbow=(s,w)=>ik(s,w,UA,FA,f>0?-1:1);
  const pitch=k=>{const p=pos(k);return 0.22*Math.sin(Math.PI*p.s)*f;};
  return {f,ph:S.ph,act,hip,sh,neck,head,lean,L,
    healthy:{ank:hf,knee:knee(hip,hf),pitch:pitch('h')},
    operated:{ank:of,knee:knee(hip,of),pitch:pitch('o')},
    caneHand:{w:grip,e:elbow(sh,grip)},railHand:{w:rh,e:elbow(sh,rh)},cane:{tip,grip},railY};
}
function cam(t){
  // follow hip smoothly
  const p=pose(t);return [p.hip[0],p.hip[1]-0.15];
}
window.KIN={pose,cam,setTimeline,state,H,R,NTOP,ss,eio,s5,seg,lerp,clamp};
})();
