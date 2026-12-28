import sys,os,ctypes,shapely
from ctypes import c_void_p as H,c_char_p,c_size_t,c_double,byref
L=ctypes.CDLL(os.path.abspath(sys.argv[1])); L.GEOS_init_r.restype=H; h=H(L.GEOS_init_r())
L.GEOSGeomFromWKB_buf_r.restype=H; L.GEOSGeomFromWKB_buf_r.argtypes=[H,c_char_p,c_size_t]; L.GEOSUnaryUnion_r.restype=H; L.GEOSUnaryUnion_r.argtypes=[H,H]; L.GEOSArea_r.argtypes=[H,H,H]
for p in sys.argv[2:]:
    t=open(p).read().strip(); g=[]
    for l in t.splitlines():
        try: x=shapely.from_wkt(l.strip().strip('"')); g+= [x] if x is not None else []
        except Exception as e: pass
    if not g: print(p,'unparsed',t[:200]); continue
    m=[y for x in g for y in shapely.get_parts(x)] ; c=shapely.GeometryCollection(m); w=c.wkb
    G=L.GEOSGeomFromWKB_buf_r(h,w,len(w)); u=L.GEOSUnaryUnion_r(h,G); d=c_double(); L.GEOSArea_r(h,u,byref(d)); print(p,'parts',len(m),'sum %.4f union %.4f'%(sum(x.area for x in m),d.value))
