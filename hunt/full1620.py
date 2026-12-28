import sys,re,shapely
sys.argv=['x',sys.argv[1]]
src=open('hunt/capi.py').read().split('import importlib')[0]; exec(src)
a,b=[shapely.from_wkb(open('data/'+n).read().strip()) for n in('full_A.wkb','full_B.wkb')]
print('full1620 parts A %.6g B %.6g I %.6g D %.6g'%(a.area,b.area,i(a,b).area,d(a,b).area))
