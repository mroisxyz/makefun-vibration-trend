import json,math,os
from bisect import bisect_left
from statistics import median as m
def g(t,v):
 n=len(t);c=3*min(v);a=[i for i in range(n)if v[i]>c]
 if len(a)<15:a=range(n)
 T=[t[i]for i in a];V=[v[i]for i in a];k=len(T);Z="insufficient_data",None
 if k<15 or T[-1]-T[0]<14:return Z
 Y=[math.log(x)for x in V]
 E=[m(Y[max(0,i-4):i+5])for i in range(k)]
 L=min(E[:6]);X=max(E);d=X-L
 if d<.13:return"no_change",None
 q=max(2,k//5);U=m(E[-q:])
 if X-U<.3*d:
  r=E[-1]-E[-q]>d*(T[-1]-T[-q])/(T[-1]-T[0]);l="sustained_rise"if r else"step_stable";p=L+(.15 if r else .6)*d
 else:l="spike_recovery";p=L+.5*(U-L)
 i=E.index(X)
 while i and E[i-1]>p:i-=1
 o=T[i];b=bisect_left(T,o)
 if b<6 or o-T[0]<10 or k-b<7 or T[-1]-o<14:return Z
 return l,o
d=os.environ.get("MAKEFUN_INPUT_DIR","/input");o=os.environ.get("MAKEFUN_OUTPUT_DIR","/output");os.makedirs(o,exist_ok=True)
for f in os.listdir(d):
 if f[-3:]==".in":
  j=json.loads(open(d+"/"+f,encoding="utf-8").readline());t=j["timestamps"];v=j["values"]
  z=dict(label="insufficient_data",onset_time=None)if not t or len(t)!=len(v)else dict(zip(("label","onset_time"),g(t,v)))
  open(o+"/"+f[:-3]+".out","w").write(json.dumps(z,separators=(",",":")))
