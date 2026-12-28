# usage: compare.py cases.json out.json ; prints per-op areas and writes digests for old/new comparison
import sys,json,random,math,time,collections,shapely
from shapely import wkt,affinity
from shapely.geometry import Polygon,box
OPS=(('U',shapely.union),('I',shapely.intersection),('D',shapely.difference),('E',lambda a,b:shapely.difference(b,a)),('S',shapely.symmetric_difference))
def run(a,b):
    r={}
    for k,f in OPS:
        try: g=f(a,b); r[k]=(g.area,g.wkb_hex if k in 'UIDES' else '')
        except Exception as x: r[k]=(float('nan'),'EXC '+str(x)[:60])
    return r
def bad(a,b,r):
    A,B=a.area,b.area; m=max(map(abs,a.bounds+b.bounds)); t=1e-9*(A+B)+1e-10*m*(a.length+b.length)
    v={k:x[0] for k,x in r.items()}
    if any(x!=x for x in v.values()): return True
    return max(abs(v['U']+v['I']-A-B),abs(v['D']+v['I']-A),abs(v['E']+v['I']-B),abs(v['S']-v['D']-v['E']))>t or min(v.values())<-t
print('GEOS',shapely.geos_version,shapely.geos_capi_version)
cs=json.load(open(sys.argv[1]))
for n,g in cs.items():
    for i in range(len(g)-1):
        a,b=wkt.loads(g[i]),wkt.loads(g[i+1]); r=run(a,b)
        print(n,i,'BAD' if bad(a,b,r) else 'ok ','A %.6g B %.6g'%(a.area,b.area),' '.join('%s %.6g'%(k,v[0]) for k,v in r.items()))
def star(R,n): return Polygon([(math.cos(t)*r,math.sin(t)*r) for t,r in sorted((R.random()*2*math.pi,R.uniform(.3,1)) for _ in range(n))])
def make(R):
    k=R.choice(['general','adjacent','sliver','rotrect','spike','lineish','ulp','ulp','near','near','mixed','mixed'])
    off=[R.uniform(-1,1)*10**R.uniform(0,6) for _ in 'xy']
    if k=='general': a,b=star(R,R.randint(4,20)),affinity.translate(star(R,R.randint(4,20)),R.uniform(-1,1),R.uniform(-1,1))
    elif k=='adjacent':
        p=star(R,R.randint(5,15)); q=star(R,R.randint(5,15)); a,b=p,q
        if p.is_valid and q.is_valid: a,b=p.intersection(q),p.difference(q)
    elif k in('sliver','lineish'):
        w=10**R.uniform(-15,-6 if k=='sliver' else -11); a=affinity.rotate(box(0,0,1,1),R.uniform(0,90)); b=affinity.rotate(box(1-w*R.random(),R.uniform(-1,.5),1+w,R.uniform(.6,2)),R.uniform(0,90),origin=(.5,.5))
        if R.random()<.3: a=affinity.rotate(box(0,0,w,1),R.uniform(0,90))
    elif k=='ulp':
        t=R.uniform(0,2*math.pi); w,h,v=[10**R.uniform(-1,2) for _ in 'whv']; c,z=math.cos(t),math.sin(t)
        nud=lambda x:math.nextafter(x,R.choice([-1e9,1e9])) if R.random()<.5 else x
        P=lambda x,y:(nud(x*c-y*z+off[0]),nud(x*z+y*c+off[1]))
        a=Polygon([P(-w,0),P(0,0),P(0,h),P(-w,h)]); b=Polygon([P(0,0),P(v,0),P(v,h),P(0,h)])
        if R.random()<.5: a=a.reverse()
        if R.random()<.5: a,b=b,a
        return k,a,b
    elif k=='near':
        e=10**R.uniform(-10,-6); q=lambda x:round(x/e)*e
        t=R.uniform(0,2*math.pi); l=10**R.uniform(0,2); c,z=math.cos(t),math.sin(t); pt=lambda x,y:(q(x*c-y*z+off[0]),q(x*z+y*c+off[1]))
        h=R.uniform(.2,2)*l; p,o=pt(0,0),pt(l,0)
        mid=[pt(l*x,0) for x in sorted(R.random() for _ in range(R.randint(1,4)))]
        a=Polygon([p]+mid+[o,pt(l*R.random(),h)]); far=Polygon([p,pt(-l,-h),pt(-l,h)])
        x=sorted(R.uniform(-.1,1.1) for _ in range(3)); sl=Polygon([pt(l*x[0],0),pt(l*x[1],0),pt(l*x[2],0)])
        b=shapely.MultiPolygon([far,sl]) if R.random()<.5 else sl
        if R.random()<.5: a,b=b,a
        return k,a,b
    elif k=='mixed':
        p=star(R,R.randint(4,10)); o=lambda:(R.uniform(-1.2,1.2),R.choice([0,R.uniform(-1.2,1.2)]))
        def one():
            t=R.randint(0,5)
            if t==0: return shapely.Point(o())
            if t==1: return shapely.MultiPoint([p.boundary.interpolate(R.random(),True) for _ in range(3)])
            if t==2: return shapely.LineString([o() for _ in range(R.randint(2,5))])
            if t==3: return shapely.LineString([p.boundary.interpolate(R.random(),True),p.boundary.interpolate(R.random(),True)])
            if t==4: return shapely.LineString([(0,0),(1+R.choice([0,1e-15,1e-12]),0)])
            return p
        a,b=one(),R.choice([p,one()])
        if R.random()<.5: a,b=b,a
    elif k=='spike':
        w=10**R.uniform(-14,-5); a=Polygon([(0,0),(1,0),(1,.5),(R.uniform(1,4),.5+w),(1,.5+2*w),(1,1),(0,1)]); a=affinity.rotate(a,R.uniform(0,360)); b=affinity.translate(star(R,8),R.uniform(-1,1),R.uniform(-1,1))
    else:
        t=R.uniform(0,90); d=10**R.uniform(-1,2); a=affinity.rotate(box(0,0,3*d,d),t,origin=(0,0)); b=affinity.rotate(box(3*d,0,6*d,d),t,origin=(0,0))
    return k,affinity.translate(a,*off),affinity.translate(b,*off)
R=random.Random(7); n=collections.Counter(); f=open(sys.argv[2],'w'); W=[]; T=time.time()
for i in range(int(sys.argv[3])):
    try: k,a,b=make(R)
    except shapely.errors.GEOSException: continue
    if a.is_empty or b.is_empty or (k!='mixed' and ('Polygon' not in a.geom_type or 'Polygon' not in b.geom_type)) or not(a.is_valid and b.is_valid): continue
    r=run(a,b); q=k!='mixed' and bad(a,b,r); q=q or (k=='ulp' and abs(r['U'][0]-a.area-b.area)>1e-3*min(a.area,b.area)); n[k]+=1; n[k,'bad']+=q
    if q and len(W)<6: W.append((k,a.wkt,b.wkt,{x:y[0] for x,y in r.items()}))
    f.write(json.dumps([i,k,q,{x:(y[0],hash(y[1]) if 0 else y[1][-400:]) for x,y in r.items()}])+'\n')
print(sorted(n.items(),key=str),'%.1fs'%(time.time()-T))

for w in W: print('BADCASE',w)
