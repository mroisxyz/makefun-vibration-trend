import json,os
from statistics import median as m
d=os.getenv("MAKEFUN_INPUT_DIR","/input");o=os.getenv("MAKEFUN_OUTPUT_DIR","/output")
for f in os.scandir(d):
 j=json.load(open(f));z=min(.3,m(j["values"])*.4)
 T,V=zip(*[(x,y)for x,y in zip(j["timestamps"],j["values"])if y>z]);n=len(T)
 l="insufficient_data";q=None
 if n>=15 and T[-1]-T[0]>=14:
  e=[sorted(V[max(0,i-2):i+3])[-2]for i in range(n)];b=m(e[:n//2]);u=m(e[-5:]);x=max(e)
  l="spike_recovery"if u<x*.75 else"sustained_rise"if u>m(e[-max(10,n//4):-5])*1.15 else"step_stable"
  c=b*(1.3 if l=="sustained_rise"else 1.15);h=[i for i in range(6,n-2)if T[i]-T[0]>=10 and min(e[i:i+3])>c]
  if h:
   i=max(i for i in h if e[i-1]<=b*1.15)if l=="step_stable"else h[0];q=(T[i-1]+T[i])/2
  else:l="no_change"
 open(o+"/"+f.name[:-3]+".out","w").write(json.dumps(dict(label=l,onset_time=q)))
