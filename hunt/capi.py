# replaces shapely's overlay by a given geos_c library: capi.py <lib> compare-args...
import sys,os,ctypes,shapely
from ctypes import c_void_p,c_char_p,c_size_t,POINTER,byref,c_ubyte
lib=os.path.abspath(sys.argv.pop(1))
if hasattr(os,'add_dll_directory'): os.add_dll_directory(os.path.dirname(lib))
L=ctypes.CDLL(lib); H=c_void_p
L.GEOS_init_r.restype=H; h=H(L.GEOS_init_r())
L.GEOSversion.restype=c_char_p; print('library',L.GEOSversion().decode(),sys.platform)
L.GEOSGeomFromWKB_buf_r.restype=H; L.GEOSGeomFromWKB_buf_r.argtypes=[H,c_char_p,c_size_t]
L.GEOSGeomToWKB_buf_r.restype=c_void_p; L.GEOSGeomToWKB_buf_r.argtypes=[H,H,POINTER(c_size_t)]
L.GEOSFree_r.argtypes=[H,c_void_p]; L.GEOSGeom_destroy_r.argtypes=[H,H]
def mk(name):
    f=getattr(L,name); f.restype=H; f.argtypes=[H,H,H]
    def op(a,b):
        A=L.GEOSGeomFromWKB_buf_r(h,a.wkb,len(a.wkb)); B=L.GEOSGeomFromWKB_buf_r(h,b.wkb,len(b.wkb)); g=f(h,A,B)
        L.GEOSGeom_destroy_r(h,A); L.GEOSGeom_destroy_r(h,B)
        if not g: raise shapely.errors.GEOSException('op failed')
        n=c_size_t(); p=L.GEOSGeomToWKB_buf_r(h,g,byref(n)); w=ctypes.string_at(p,n.value); L.GEOSFree_r(h,p); L.GEOSGeom_destroy_r(h,g)
        return shapely.from_wkb(w)
    return op
u,i,d,s=[mk(x) for x in('GEOSUnion_r','GEOSIntersection_r','GEOSDifference_r','GEOSSymDifference_r')]
import importlib.util
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'compare.py')).read()
src=src.replace("('U',shapely.union),('I',shapely.intersection),('D',shapely.difference),('E',lambda a,b:shapely.difference(b,a)),('S',shapely.symmetric_difference)","('U',u),('I',i),('D',d),('E',lambda a,b:d(b,a)),('S',s)")
assert "('U',u)" in src
exec(compile(src,'compare','exec'))
