import numpy as np, rasterio, geopandas as gpd, json, shapely
from shapely.geometry import shape
from shapely.ops import unary_union, linemerge
from rasterio.features import geometry_mask, rasterize
from pyproj import Transformer
ctx=gpd.read_file('/home/claude/ctx/ctx_raw.geojson')
sa=ctx[ctx.name=='Saudi Arabia'].geometry.iloc[0]; ye=ctx[ctx.name=='Yemen'].geometry.iloc[0]
border=sa.boundary.intersection(ye.buffer(0.01))
print(border.geom_type, round(border.length,2))
reg=gpd.read_file('/home/claude/pkg/regional_context.geojson')
src=rasterio.open('/home/claude/pkg/population_context_2026.tif')
a=src.read(1); valid=a!=src.nodata
# region id raster
rid=rasterize([(g,i+1) for i,g in enumerate(reg.geometry)],out_shape=a.shape,transform=src.transform,fill=0,dtype='uint8')
rows,cols=np.nonzero(valid)
xs,ys=rasterio.transform.xy(src.transform,rows,cols)
xs=np.asarray(xs);ys=np.asarray(ys); vals=a[rows,cols].astype('float64'); rr=rid[rows,cols]
tr=Transformer.from_crs(4326,32638,always_xy=True)
X,Y=tr.transform(xs,ys)
bx,by=tr.transform(*np.array([c for ln in getattr(border,'geoms',[border]) for c in ln.coords]).T)
# build projected border geometry
lines=[]
for ln in getattr(border,'geoms',[border]):
    cx,cy=tr.transform(*np.array(ln.coords).T); lines.append(shapely.LineString(np.c_[cx,cy]))
B=shapely.MultiLineString(lines)
shapely.prepare(B)
pts=shapely.points(X,Y)
d=shapely.distance(pts,B)/1000.0
bands=[(0,10),(10,25),(25,50),(50,1e9)]
out=[]
for i,r in reg.iterrows():
    m=rr==i+1; tot=vals[m].sum()
    row=dict(region=r.region,name=r.name_en,pixel_center_total=round(tot))
    for lo,hi in bands:
        s=vals[m&(d>=lo)&(d<hi)].sum(); row[f'{lo}-{int(hi) if hi<1e8 else "plus"}km']=round(s); row[f'{lo}-{int(hi) if hi<1e8 else "plus"}km_pct']=round(100*s/tot,1)
    out.append(row)
import pandas as pd
df=pd.DataFrame(out); print(df.to_string())
df.to_csv('border_exposure_2026.csv',index=False)
allm=rr>0
print('all regions <10km', round(vals[allm&(d<10)].sum()), '<25km', round(vals[allm&(d<25)].sum()), 'total', round(vals[allm].sum()))
# border geojson for map (simplified) and 10/25 km band polygons
bl=gpd.GeoSeries([B],crs=32638)
b10=bl.buffer(10000).intersection(gpd.GeoSeries([sa],crs=4326).to_crs(32638).iloc[0])
b25=bl.buffer(25000).intersection(gpd.GeoSeries([sa],crs=4326).to_crs(32638).iloc[0])
g=gpd.GeoDataFrame({'band':['0-10 km','10-25 km']},geometry=[b10.iloc[0],b25.iloc[0].difference(b10.iloc[0])],crs=32638).to_crs(4326)
g['geometry']=g.geometry.simplify(0.003)
g.to_file('border_bands.geojson',driver='GeoJSON')
gpd.GeoSeries([border],crs=4326).simplify(0.002).to_file('border_line.geojson',driver='GeoJSON')
