import json,sys,collections
a=[json.loads(l) for l in open(sys.argv[1])];b=[json.loads(l) for l in open(sys.argv[2])]
c=collections.Counter();ex=[]
for x,y in zip(a,b):
    assert x[0]==y[0]
    if x[3]!=y[3]:
        s=(x[1],'bad' if x[2] else 'ok','bad' if y[2] else 'ok'); c[s]+=1
        if c[s]<4: ex.append((s,x[0],{k:(x[3][k][0],y[3][k][0]) for k in x[3] if x[3][k]!=y[3][k]}))
print('pairs',len(a),'changed',sum(c.values()));[print(k,v) for k,v in sorted(c.items())];[print(e) for e in ex]
