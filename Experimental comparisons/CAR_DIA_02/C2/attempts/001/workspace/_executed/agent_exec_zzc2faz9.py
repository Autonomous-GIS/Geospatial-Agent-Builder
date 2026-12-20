import geopandas as gpd,pandas as pd,numpy as np,matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
from pathlib import Path
import os,json
root=Path(os.environ['AGENT_DATA_DIR']); work=Path(os.environ['AGENT_WORKSPACE'])
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy().to_crs(26912)
r['geomkey']=r.geometry.normalize().to_wkb(hex=True)
source_len_with_copies=r.length.sum()/1000
r_unique=r.drop_duplicates('geomkey').copy()
unique_source_len=r_unique.length.sum()/1000
trp=tr[['GEOID','ALAND','NAME','geometry']].to_crs(26912)
clip=gpd.overlay(r_unique[['LINEARID','MTFCC','geometry']],trp[['GEOID','geometry']],how='intersection',keep_geom_type=True).sort_values(['LINEARID','GEOID']).reset_index(drop=True)
clip['part_len_km']=clip.length/1000
lengths={}; counts={}
for lid,g in clip.groupby('LINEARID',sort=False):
 prior=None
 for row in g.itertuples(index=False):
  geom=row.geometry; unique=geom if prior is None else geom.difference(prior)
  if unique.length>1e-7:
   lengths[row.GEOID]=lengths.get(row.GEOID,0)+unique.length/1000
   counts[row.GEOID]=counts.get(row.GEOID,0)+1
  prior=geom if prior is None else prior.union(geom)
agg=pd.DataFrame({'GEOID':list(lengths),'road_length_km':[lengths[k] for k in lengths],'assigned_unique_geometry_count':[counts[k] for k in lengths]})
out=tr.merge(agg,on='GEOID',how='left',validate='one_to_one')
out[['road_length_km','assigned_unique_geometry_count']]=out[['road_length_km','assigned_unique_geometry_count']].fillna(0)
out['land_area_km2']=out.ALAND/1e6
out['road_length_km_per_land_km2']=out.road_length_km/out.land_area_km2
out['density_quintile']=pd.qcut(out.road_length_km_per_land_km2,q=5,labels=False)+1
out['total_length_quintile']=pd.qcut(out.road_length_km,q=5,labels=False)+1
# CSV
cols=['GEOID','NAME','land_area_km2','road_length_km','road_length_km_per_land_km2','assigned_unique_geometry_count','density_quintile','total_length_quintile']
out[cols].sort_values('GEOID').to_csv(work/'tract_road_values.csv',index=False,float_format='%.6f')
# map
colors=['#eff3ff','#bdd7e7','#6baed6','#3182bd','#08519c']
fig,axes=plt.subplots(1,2,figsize=(14.4,9.0),constrained_layout=False); fig.patch.set_facecolor('white')
for ax,field,qfield,title,unit,fmt in [
 (axes[0],'road_length_km_per_land_km2','density_quintile','Mapped road-feature density','km line length per km² land',lambda x:f'{x:.2f}'),
 (axes[1],'road_length_km','total_length_quintile','Total mapped road-feature length','km line length',lambda x:f'{x:,.1f}')]:
 out.plot(column=qfield,categorical=True,cmap=ListedColormap(colors),ax=ax,linewidth=.5,edgecolor='#f8f8f8',legend=False)
 out.boundary.plot(ax=ax,color='#8b9299',linewidth=.35,zorder=3); ax.set_aspect('equal'); ax.set_axis_off()
 ax.set_title(title,fontsize=15,fontweight='bold',loc='left',pad=10)
 handles=[]
 for i in range(1,6):
  v=out.loc[out[qfield]==i,field]
  handles.append(Patch(facecolor=colors[i-1],edgecolor='#777777',linewidth=.3,label=f'Q{i}: {fmt(v.min())}–{fmt(v.max())}'))
 ax.legend(handles=handles,title=f'Quintile range\n({unit})',loc='lower left',frameon=True,framealpha=.96,facecolor='white',edgecolor='#dddddd',fontsize=9,title_fontsize=9)
 ax.text(.01,.98,'Lower density' if qfield=='density_quintile' else 'Fewer total km',transform=ax.transAxes,va='top',ha='left',fontsize=9,color='#333',bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=2))
fig.suptitle('Coconino County, Arizona | road infrastructure by census tract',x=.5,y=.975,fontsize=19,fontweight='bold')
fig.text(.5,.925,'39 tracts • unique road-feature geometry clipped to tracts • separate tract quintiles in each panel',ha='center',fontsize=11,color='#444')
fig.text(.5,.035,'Density = mapped line km / Census land km². Total = mapped line km. Quintile colors are ranks, not comparable values across panels.\nSource: user-supplied Arizona tract and road GeoPackages; source vintage unspecified. EPSG:26912 for lengths.',ha='center',fontsize=9,color='#4b4b4b')
fig.subplots_adjust(left=.035,right=.97,top=.88,bottom=.12,wspace=.06)
fig.savefig(work/'coconino_road_map.png',dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# numerical key print
print('records selected',len(r),'unique geometries',len(r_unique),'duplicate records removed',len(r)-len(r_unique),'duplicate extra km',source_len_with_copies-unique_source_len)
print('overlay sum raw',clip.part_len_km.sum(),'unique geometry total',unique_source_len,'allocated total',out.road_length_km.sum(),'boundary excess',clip.part_len_km.sum()-out.road_length_km.sum())
print('rho',out.road_length_km_per_land_km2.corr(out.road_length_km,method='spearman'))
print(pd.crosstab(out.density_quintile,out.total_length_quintile))
print('density quintiles',[(i,out.loc[out.density_quintile==i,'road_length_km_per_land_km2'].min(),out.loc[out.density_quintile==i,'road_length_km_per_land_km2'].max()) for i in range(1,6)])
print('total quintiles',[(i,out.loc[out.total_length_quintile==i,'road_length_km'].min(),out.loc[out.total_length_quintile==i,'road_length_km'].max()) for i in range(1,6)])
