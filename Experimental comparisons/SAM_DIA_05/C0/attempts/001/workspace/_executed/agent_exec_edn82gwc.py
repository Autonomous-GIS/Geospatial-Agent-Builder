# recompute key arrays in self-contained quick run and boundary overlap
import geopandas as gpd,pandas as pd,numpy as np,os,shapely
p=os.environ['AGENT_DATA_DIR'];t=gpd.read_file(os.path.join(p,'tracts_az.gpkg'));t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy().reset_index(drop=True);r=gpd.read_file(os.path.join(p,'roads_az.gpkg'),where="county_geoid = '04013'").reset_index(drop=True)
t=t.to_crs(26912);r=r.to_crs(26912)
j=gpd.sjoin(r[['geometry']],t[['GEOID','geometry']],predicate='intersects');ri=j.index.to_numpy();ti=j.index_right.to_numpy(); rg=r.geometry.to_numpy();tg=t.geometry.to_numpy()
cl=shapely.intersection(rg[ri],tg[ti]); bd=shapely.intersection(rg[ri],shapely.boundary(tg[ti])); clm=shapely.length(cl); bdm=shapely.length(bd); ful=shapely.length(rg[ri]);
a=pd.DataFrame({'ti':ti,'cl':clm,'bd':bdm,'ful':ful}); z=a.groupby('ti').sum();
x=pd.DataFrame({'GEOID':t.GEOID,'NAME':t.NAME,'area':t.ALAND/1e6,'geomarea':t.area/1e6}).join(z);x['density']=x.cl/1000/x.area;x['inflation']=x.ful/x.cl;x['boundary_km']=x.bd/1000;x['boundary_share']=x.bd/x.cl
print('top10');print(x.sort_values('density',ascending=False).head(10)[['GEOID','NAME','area','density','inflation','boundary_km','boundary_share','geomarea']].to_string())
print('top decile boundaries',x.nlargest(101,'density').boundary_share.describe(percentiles=[.5,.9,.99]).to_dict());print('largest geometry discrepancy', ((x.geomarea-x.area).abs()/x.area).nlargest(10))
print('area-density corr',x.area.corr(x.density),x.area.corr(x.density,method='spearman'))
print('95pct',x.density.quantile(.95),'median',x.density.median(),'max')
print('top decile areas median',x.nlargest(101,'density').area.median(),'overall',x.area.median())