import json,math,os
def m(x):
 s=sorted(x);n=len(s)
 return s[n//2]if n%2 else(s[n//2-1]+s[n//2])/2
def g(t,v):
 n=len(t);a=[i for i in range(n)if v[i]>3*min(v)]
 if len(a)<15:a=range(n)
 T=[t[i]for i in a];V=[v[i]for i in a];k=len(T)
 if k<15 or T[-1]-T[0]<14:return"insufficient_data",None
 Y=[math.log(x)for x in V]
 E=[m(Y[max(0,i-4):i+5])for i in range(k)]
 L=m(E[:6]);q=max(2,k//10);U=m(E[-q:]);X=max(E);d=X-L
 if d<.15:return"no_change",None
 if X-max(L,U)>.25 and U-L<.65*(X-L):l="spike_recovery";z=max(L,U)+.2*(X-max(L,U))
 elif U-m(E[-2*q:-q])>.12*d and X-U<.25*d:l="sustained_rise";z=L+.12*d
 else:l="step_stable";z=L+.5*(U-L)
 j=E.index(X);i=j
 while i and E[i-1]>z:i-=1
 o=T[i]
 P=[x for x in T if x<o];R=[x for x in T if x>=o]
 if len(R)<=5 and P and T[-1]-(P[-1]+R[0])/2<7:return"insufficient_data",None
 if len(P)<6 or o-T[0]<10 or len(R)<7 or T[-1]-o<14:return"insufficient_data",None
 return l,round(o,4)
d=os.environ.get("MAKEFUN_INPUT_DIR","/input");o=os.environ.get("MAKEFUN_OUTPUT_DIR","/output");os.makedirs(o,exist_ok=True)
for f in os.listdir(d):
 if f[-3:]==".in":
  j=json.loads(open(d+"/"+f,encoding="utf-8").readline());t=j["timestamps"];v=j["values"]
  z=dict(label="insufficient_data",onset_time=None)if not t or len(t)!=len(v)else dict(zip(("label","onset_time"),g(t,v)))
  open(o+"/"+f[:-3]+".out","w").write(json.dumps(z,separators=(",",":")))
