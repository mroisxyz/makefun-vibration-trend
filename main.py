import json,math,os
def md(x):
 s=sorted(x);n=len(s)
 return s[n//2]if n%2 else(s[n//2-1]+s[n//2])/2
def rm(y,w=9):
 h=w//2
 return[md(y[max(0,i-h):i+h+1])for i in range(len(y))]
def sv(t,v):
 n=len(t);a=[i for i in range(n)if v[i]>3*min(v)]
 if len(a)<15:a=list(range(n))
 ta=[t[i]for i in a];va=[v[i]for i in a];k=len(ta)
 if k<15 or ta[-1]-ta[0]<14:return"insufficient_data",None
 E=rm([math.log(x)for x in va])
 L=md(E[:6]);q=max(2,k//10);tl=md(E[-q:]);mx=max(E);d=mx-L
 if d<.15:return"no_change",None
 sp=mx-max(L,tl)>.25 and tl-L<.65*(mx-L)
 if sp:lb="spike_recovery";g=max(L,tl)+.2*(mx-max(L,tl))
 elif tl-md(E[-2*q:-q])>.12*d and mx-tl<.25*d:lb="sustained_rise";g=L+.12*d
 else:lb="step_stable";g=L+.5*(tl-L)
 p=E.index(mx);rs=[];i=0
 while i<k:
  if E[i]>g:
   j=i
   while j<k and E[j]>g:j+=1
   rs.append((i,j));i=j
  else:i+=1
 o=ta[min(rs,key=lambda r:min(abs(r[0]-p),abs(r[1]-1-p)))[0]]if rs else ta[p]
 P=[x for x in ta if x<o];R=[x for x in ta if x>=o]
 if len(R)<=5 and P and ta[-1]-(P[-1]+R[0])/2<7:return"insufficient_data",None
 if len(P)<6 or o-ta[0]<10 or len(R)<7 or ta[-1]-o<14:return"insufficient_data",None
 return lb,round(o,4)
d=os.environ.get("MAKEFUN_INPUT_DIR","/input");o=os.environ.get("MAKEFUN_OUTPUT_DIR","/output");os.makedirs(o,exist_ok=True)
for f in os.listdir(d):
 if f.endswith(".in"):
  j=json.loads(open(os.path.join(d,f),encoding="utf-8").readline());t=j["timestamps"];v=j["values"]
  z=dict(zip(("label","onset_time"),sv(t,v)))if t and len(t)==len(v)else{"label":"insufficient_data","onset_time":None}
  open(os.path.join(o,f[:-3]+".out"),"w").write(json.dumps(z,separators=(",",":")))
