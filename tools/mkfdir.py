import numpy as np, json, rasterio, math
from pysheds.grid import Grid
from PIL import Image
from scipy import ndimage
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
from rasterio.features import rasterize
grid=Grid.from_raster('dem2m.tif'); dem=grid.read_raster('dem2m.tif')
fl=grid.fill_depressions(grid.fill_pits(dem)); inf=grid.resolve_flats(fl); fdir=np.asarray(grid.flowdir(inf))
src=rasterio.open('dem2m.tif'); d=src.read(1); dep=np.asarray(fl)-d; dep[d<-9000]=0
meta=json.load(open('fdir.json')); c0=int(round((meta['x0']-src.transform.c)/2)); r0=int(round((src.transform.f-meta['y0'])/2))
sl=(slice(r0,r0+meta['h']),slice(c0,c0+meta['w']))
f=fdir[sl]; dd=d[sl]; dp=dep[sl]
print('dir values',np.unique(f)[:20])
code=np.zeros(f.shape,'uint8')
for i,v in enumerate((64,128,1,2,4,8,16,32)): code[f==v]=i+1
code[dd<-9000]=0
m=dep>0.15; lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1))
keep=np.zeros(n+1,bool); keep[1:]=(sz>=25)&(sz<50000); low=keep[lab][sl]
B=np.zeros(f.shape,'uint8'); B[low]=128
tf=Transformer.from_crs(4326,26918,always_xy=True).transform
T=rasterio.Affine(2,0,meta['x0'],0,-2,meta['y0'])
canal=[];pond=[]
for ft in json.load(open('hyd1.geojson'))['features']:
    g=transform(tf,shape(ft['geometry']))
    if g.area>1e6: continue
    xs=g.minimum_rotated_rectangle.exterior.coords; L=max(math.dist(xs[0],xs[1]),math.dist(xs[1],xs[2]))
    (canal if L>700 and g.area/L<60 else pond).append(g)
if pond: B[rasterize([(g,1) for g in pond],out_shape=f.shape,transform=T)==1]=170
B[rasterize([(g.buffer(4),1) for g in canal],out_shape=f.shape,transform=T)==1]=200
B[dd<-9000]=255
G=np.clip(dp/0.05,0,255).astype('uint8')
Image.fromarray(np.dstack([code*28,G,B]).astype('uint8')).save('fdir.png',optimize=True)
print({v:int((B==v).sum()) for v in (0,128,170,200,255)}, 'dir0 on land',int(((code==0)&(B!=255)).sum()))
np.save('code.npy',code)
