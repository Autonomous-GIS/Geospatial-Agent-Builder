import geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
from pathlib import Path
import os, json, textwrap
root=Path(os.environ['AGENT_DATA_DIR']); work=Path(os.environ['AGENT_WORKSPACE'])
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy()
trp=tr[['GEOID','ALAND','NAME','geometry']].to_crs(26912)
rp=r[['LINEARID','MTFCC','geometry']].to_crs(26912)
clip=gpd.overlay(rp,trp[['GEOID','geometry']],how='intersection',keep_geom_type=True).sort_values(['LINEARID','GEOID']).reset_index(drop=True)
lengths={}; feature_counts={}
for lid,group in clip.groupby('LINEARID',sort=False):
    prior=None
    for row in group.itertuples(index=False):
        geom=row.geometry
        unique=geom if prior is None else geom.difference(prior)
        if unique.length>1e-7:
            lengths[row.GEOID]=lengths.get(row.GEOID,0)+unique.length/1000
            feature_counts[row.GEOID]=feature_counts.get(row.GEOID,0)+1
        prior=geom if prior is None else prior.union(geom)
agg=pd.DataFrame({'GEOID':list(lengths.keys()),'road_length_km':[lengths[k] for k in lengths], 'assigned_source_feature_count':[feature_counts[k] for k in lengths]})
mapdf=tr.merge(agg,on='GEOID',how='left',validate='one_to_one')
mapdf[['road_length_km','assigned_source_feature_count']]=mapdf[['road_length_km','assigned_source_feature_count']].fillna(0)
mapdf['land_area_km2']=mapdf.ALAND/1e6
mapdf['road_length_km_per_land_km2']=mapdf.road_length_km/mapdf.land_area_km2
qdef={'density':('road_length_km_per_land_km2','density_quintile'),'total':('road_length_km','total_length_quintile')}
for _,(field,qfield) in qdef.items():
    mapdf[qfield]=pd.qcut(mapdf[field],q=5,labels=False,duplicates='drop').astype(int)+1
# observed range labels
colors=['#eff3ff','#bdd7e7','#6baed6','#3182bd','#08519c']
fig,axes=plt.subplots(1,2,figsize=(14.4,9.0),constrained_layout=False)
fig.patch.set_facecolor('#ffffff')
for ax,(metric,(field,qfield)) in zip(axes,[('Density',qdef['density']),('Total length',qdef['total'])]):
    cmap=ListedColormap(colors)
    mapdf.plot(column=qfield,categorical=True,cmap=cmap,ax=ax,linewidth=0.5,edgecolor='#f8f8f8',legend=False)
    mapdf.boundary.plot(ax=ax,color='#8b9299',linewidth=0.35,zorder=3)
    ax.set_aspect('equal'); ax.set_axis_off()
    ax.set_title('Mapped road-feature density' if metric=='Density' else 'Total mapped road-feature length',fontsize=15,fontweight='bold',loc='left',pad=10)
    if metric=='Density':
        units='km line length per km² land'
        fmt=lambda v:f'{v:.2f}'
    else:
        units='km line length'
        fmt=lambda v:f'{v:,.0f}'
    handles=[]
    for i in range(1,6):
        vals=mapdf.loc[mapdf[qfield]==i,field]
        handles.append(Patch(facecolor=colors[i-1],edgecolor='#777777',linewidth=.3,label=f'Q{i}: {fmt(vals.min())}–{fmt(vals.max())}'))
    ax.legend(handles=handles,title=f'Quintile range\n({units})',loc='lower left',frameon=True,framealpha=.96,facecolor='white',edgecolor='#dddddd',fontsize=9,title_fontsize=9)
    ax.text(0.01,0.98,'Lower density' if metric=='Density' else 'Fewer total km',transform=ax.transAxes,va='top',ha='left',fontsize=9,color='#333333',bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=2))
fig.suptitle('Coconino County, Arizona | road infrastructure by census tract',x=.5,y=.975,fontsize=19,fontweight='bold')
fig.text(.5,.925,'39 tracts • road-feature line length clipped to tracts • separate tract quintiles in each panel',ha='center',fontsize=11,color='#444444')
fig.text(.5,.035,'Density = mapped line km / Census land km². Total = mapped line km. Quintile colors are ranks, not comparable values across panels.\nSource: user-supplied Arizona tract and road GeoPackages; source vintage unspecified. EPSG:26912 for lengths.',ha='center',fontsize=9,color='#4b4b4b')
fig.subplots_adjust(left=.035,right=.97,top=.88,bottom=.12,wspace=.06)
png=work/'coconino_road_map.png'; fig.savefig(png,dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# table output
csv_cols=['GEOID','NAME','land_area_km2','road_length_km','road_length_km_per_land_km2','assigned_source_feature_count','density_quintile','total_length_quintile']
mapdf[csv_cols].sort_values('GEOID').to_csv(work/'tract_road_values.csv',index=False,float_format='%.6f')
print(png, png.stat().st_size, (work/'tract_road_values.csv').stat().st_size)
print('bounds ranges')
for _,(field,qf) in qdef.items():
 print(qf,[(i,round(mapdf.loc[mapdf[qf]==i,field].min(),3),round(mapdf.loc[mapdf[qf]==i,field].max(),3),int((mapdf[qf]==i).sum())) for i in range(1,6)])
print('summary density',mapdf.road_length_km_per_land_km2.describe().to_dict())
print('summary total',mapdf.road_length_km.describe().to_dict())
