import json,math,os,re
from bisect import bisect_left as bl,bisect_right as br
W=re.compile(r"[^\W_]+",re.U)
def md(x):
 s=sorted(x);n=len(s)
 if n%2:return s[n//2]
 return .5*(s[n//2-1]+s[n//2])
def pc(x,q):
 s=sorted(x);n=len(s)
 if n==1:return s[0]
 p=q*(n-1);i=int(p);j=min(n-1,i+1);f=p-i
 return s[i]*(1-f)+s[j]*f
def rq(y,w,q):
 h=w//2;n=len(y)
 return [pc(y[max(0,i-h):i+h+1],q) for i in range(n)]
def ft(v):
 s=sorted(x for x in v if x>0)
 if len(s)<4:return None
 L=max(3,int(.6*len(s)));r=0;t=None
 for i in range(min(L,len(s)-1)):
  a,b=s[i],s[i+1]
  if a>0 and b/a>r:
   r=b/a
   if r>=3:t=math.sqrt(a*b)
 return t if r>=3 else None
def solve(t,v):
 n=len(t);th=ft(v)
 ix=range(n) if th is None else [i for i in range(n) if v[i]>th]
 ta=[t[i] for i in ix];va=[v[i] for i in ix];na=len(ta)
 if na<15:return "insufficient_data",None
 if ta[-1]-ta[0]<14:return "insufficient_data",None
 y=[math.log(x if x>0 else 1e-9) for x in va]
 w=9 if na>=25 else 7 if na>=12 else 5
 E=rq(y,w,.8);ym=rq(y,w,.5)
 m=md([abs(E[i]-ym[i]) for i in range(na)]);sg=1.4826*m if m>0 else .05
 ef=max(4*sg,.15);pk=E.index(max(E))
 d=[abs(E[i+1]-E[i]) for i in range(na-1)];mm=md(d);sr=1.4826*mm/math.sqrt(2) if mm>0 else .05
 tw=.25*(ta[-1]-ta[0]);K=max(8,na//6);hq=pc(E,.85)
 cd=[i for i in range(na) if E[i]>=hq]
 if len(cd)>60:cd=cd[::max(1,len(cd)//60)][:60]
 cd=sorted(set(cd)|{pk})
 bs=-1e9;bi=pk;bp=bq=md(E)
 for i in cd:
  ti=ta[i];a=bl(ta,ti-tw,0,i)
  if i-a<K:a=max(0,i-K)
  b=br(ta,ti+tw,i+1,na)
  if b-i-1<K:b=min(na,i+1+K)
  if i-a<5 or b-i-1<5:continue
  p=md(E[a:i]);q=md(E[i+1:b]);s=E[i]-max(p,q)
  if s>bs:bs,bi,bp,bq=s,i,p,q
 sp=bs>max(3*sr,.25) and bq-bp<.65*bs and abs(bq-bp)<.6*bs
 lo=max(6,na//8);hi=na-max(6,na//8)
 P=[0.]
 for x in ym:P.append(P[-1]+x)
 T=P[na];c=lo;dl=0
 for i in range(lo,hi):
  dd=(T-P[i])/(na-i)-P[i]/i
  if dd>dl:dl,c=dd,i
 lp=P[c]/c;lq=(T-P[c])/(na-c)
 if not sp and dl<ef:return "no_change",None
 q=max(2,na//10);la=md(E[-q:]);pr=md(E[-2*q:-q])
 ri=not sp and la-pr>.12*dl and max(E)-la<.25*dl
 if sp:lb="spike_recovery";tg=max(bp,bq)+.15*bs;pf=bi
 elif ri:lb="sustained_rise";tg=lp+.12*(max(E)-lp);pf=c
 else:lb="step_stable";tg=lp+.5*(lq-lp);pf=c
 rs=[];i=0
 while i<na:
  if E[i]>tg:
   j=i
   while j<na and E[j]>tg:j+=1
   rs.append((i,j));i=j
  else:i+=1
 if rs:
  r=min(rs,key=lambda r:(0 if r[0]<=pf<r[1] else 1,min(abs(r[0]-pf),abs(r[1]-1-pf))))
  i0=r[0]
  if i0 and E[i0]!=E[i0-1]:
   f=(tg-E[i0-1])/(E[i0]-E[i0-1]);f=min(1,max(0,f));on=ta[i0-1]+f*(ta[i0]-ta[i0-1])
  else:on=ta[i0]
 else:on=ta[pk]
 on=min(max(on,ta[0]),ta[-1])
 pr=[x for x in ta if x<on];po=[x for x in ta if x>=on]
 if len(po)<=5 and pr:
  mi=.5*(pr[-1]+po[0])
  if ta[-1]-mi<7:return "insufficient_data",None
 if not(len(pr)>=6 and on-ta[0]>=10 and len(po)>=7 and ta[-1]-on>=14):return "insufficient_data",None
 return lb,round(on,4)
def main():
 d=os.environ.get("MAKEFUN_INPUT_DIR","/input");o=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
 os.makedirs(o,exist_ok=True)
 for f in sorted(os.listdir(d)):
  if f.endswith(".in"):
   x=json.loads(open(os.path.join(d,f),encoding="utf-8").readline())
   t=x.get("timestamps") or [];v=x.get("values") or []
   if not t or len(t)!=len(v):a={"label":"insufficient_data","onset_time":None}
   else:
    lb,on=solve(t,v);a={"label":lb,"onset_time":on}
   open(os.path.join(o,f[:-3]+".out"),"w",encoding="utf-8").write(json.dumps(a,separators=(",",":")))
main()
