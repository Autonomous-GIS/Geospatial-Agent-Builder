import os, geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from shapely.ops import unary_union
from pyproj import Transformer

DATA=os.environ['AGENT_DATA_DIR']; WS=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(os.path.join(DATA,'tracts_az.gpkg'),layer='tracts')
roads=gpd.read_file(os.path.join(DATA,'roads_az.gpkg'),layer='roads')
tracts=tracts[(tracts.STATEFP=='04')&(tracts.COUNTYFP=='005')].copy().to_crs('EPSG:26912').reset_index(drop=True)
roads=roads[(roads.state_code=='AZ')&(roads.county_geoid=='04005')].copy().to_crs('EPSG:26912').reset_index(drop=True)
assert len(tracts)==39 and len(roads)>0
assert tracts.GEOID.is_unique and tracts.ALAND.gt(0).all()
assert not tracts.geometry.is_empty.any() and not roads.geometry.is_empty.any()
# Dissolve coincident/overlapping source lines into a unique mapped line footprint.
county_geom=unary_union(tracts.geometry.values)
network=unary_union(roads.geometry.values).intersection(county_geom)
# Shared internal tract boundary linework is apportioned 50/50 to adjacent tracts,
# avoiding duplicate allocation of roads that follow a tract boundary.
all_boundaries=unary_union(tracts.geometry.boundary.values)
internal_boundaries=all_boundaries.difference(county_geom.boundary)
rows=[]
for _,tr in tracts.iterrows():
    clipped=network.intersection(tr.geometry).length
    shared=network.intersection(tr.geometry.boundary.intersection(internal_boundaries)).length
    rows.append({'GEOID':tr.GEOID,'tract_name':tr.NAMELSAD,'land_area_km2':tr.ALAND/1e6,
                 'mapped_line_km':(clipped-0.5*shared)/1000})
metrics=pd.DataFrame(rows)
# Count distinct source feature records intersecting each tract (features crossing a boundary can occur in both counts).
pairs=gpd.sjoin(roads[['LINEARID','geometry']],tracts[['GEOID','geometry']],how='inner',predicate='intersects')
counts=pairs.groupby('GEOID').LINEARID.nunique().rename('source_feature_records_intersecting_tract')
metrics=metrics.merge(counts,on='GEOID',how='left').fillna({'source_feature_records_intersecting_tract':0})
metrics['source_feature_records_intersecting_tract']=metrics.source_feature_records_intersecting_tract.astype(int)
metrics['mapped_line_density_km_per_land_km2']=metrics.mapped_line_km/metrics.land_area_km2
metrics['density_rank']=metrics.mapped_line_density_km_per_land_km2.rank(method='min',ascending=False).astype(int)
metrics['total_length_rank']=metrics.mapped_line_km.rank(method='min',ascending=False).astype(int)
metrics=metrics.merge(tracts[['GEOID','NAME','INTPTLAT','INTPTLON']],on='GEOID',how='left')
metrics=metrics[['GEOID','NAME','tract_name','land_area_km2','mapped_line_km','mapped_line_density_km_per_land_km2','source_feature_records_intersecting_tract','density_rank','total_length_rank','INTPTLAT','INTPTLON']].sort_values('GEOID')
# Analytical validation: all dissolved mapped length is represented exactly once across tracts.
assert abs(metrics.mapped_line_km.sum()-network.length/1000)<1e-5
assert metrics.GEOID.nunique()==39 and metrics.mapped_line_km.gt(0).all()
# Independent quintile classification for each representation.
def breaks_for(col):
    return np.quantile(metrics[col].to_numpy(),[0,.2,.4,.6,.8,1])
def labels_for(b,fmt):
    labels=[]
    for i in range(5):
        if i==0: labels.append('≤ '+fmt(b[i+1]))
        elif i==4: labels.append('> '+fmt(b[i]))
        else: labels.append('> '+fmt(b[i])+' – '+fmt(b[i+1]))
    return labels
def cls(v,b): return np.searchsorted(b[1:-1],v,side='right')
bd=breaks_for('mapped_line_density_km_per_land_km2')
bt=breaks_for('mapped_line_km')
metrics['density_class']=cls(metrics.mapped_line_density_km_per_land_km2.to_numpy(),bd)
metrics['total_class']=cls(metrics.mapped_line_km.to_numpy(),bt)
# CSV deliverable
csv_path=os.path.join(WS,'tract_road_values.csv')
metrics.drop(columns=['density_class','total_class']).to_csv(csv_path,index=False,float_format='%.6f')

# Map, with a small Flagstaff detail inset in each countywide panel.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
fig,axes=plt.subplots(1,2,figsize=(16,9))
fig.subplots_adjust(left=.035,right=.985,top=.83,bottom=.20,wspace=.12)
cmap=plt.get_cmap('cividis',5)
colors=[cmap(i) for i in range(5)]
plotg=tracts.merge(metrics[['GEOID','density_class','total_class']],on='GEOID')
# shared inset extent based on high-density Flagstaff tract cluster
flag=tracts[tracts.GEOID.isin(metrics.sort_values('mapped_line_density_km_per_land_km2',ascending=False).head(10).GEOID)]
minx,miny,maxx,maxy=flag.total_bounds
padx=(maxx-minx)*.15; pady=(maxy-miny)*.15
ix=(minx-padx,maxx+padx); iy=(miny-pady,maxy+pady)
for ax,col,title,subtitle,b,fmt in [
    (axes[0],'density_class','Density: unique mapped linework per land area','km of mapped linework per km² of Census land area',bd,lambda x:f'{x:.2f}'),
    (axes[1],'total_class','Total: unique mapped linework','km of mapped linework in tract',bt,lambda x:f'{x:,.0f}')]:
    for k in range(5):
        sel=plotg[plotg[col]==k]
        if not sel.empty: sel.plot(ax=ax,color=colors[k],edgecolor='#ffffff',linewidth=.42,zorder=2)
    tracts.boundary.plot(ax=ax,color='#4d5961',linewidth=.52,zorder=3)
    ax.set_title(title,loc='left',fontsize=14,fontweight='bold',pad=9)
    ax.text(0,1.005,subtitle,transform=ax.transAxes,ha='left',va='bottom',fontsize=9,color='#35424a')
    ax.set_axis_off()
    # local inset: same values and same class colors as the main panel
    ins=ax.inset_axes([.59,.045,.37,.32])
    for k in range(5):
        sel=plotg[plotg[col]==k]
        if not sel.empty: sel.plot(ax=ins,color=colors[k],edgecolor='white',linewidth=.65,zorder=2)
    flag.boundary.plot(ax=ins,color='#4d5961',linewidth=.45,zorder=3)
    ins.set_xlim(ix); ins.set_ylim(iy); ins.set_aspect('equal'); ins.set_xticks([]); ins.set_yticks([])
    ins.set_facecolor('white')
    for sp in ins.spines.values(): sp.set_edgecolor('#303a40'); sp.set_linewidth(.8)
    ins.text(.03,.97,'Flagstaff detail',transform=ins.transAxes,ha='left',va='top',fontsize=8,fontweight='bold',color='#1b252b',bbox=dict(facecolor='white',alpha=.84,edgecolor='none',pad=1.5))
    leglabels=labels_for(b,fmt)
    handles=[Patch(facecolor=colors[i],edgecolor='none',label=leglabels[i]) for i in range(5)]
    ax.legend(handles=handles,title='Quintiles (computed separately)',loc='upper center',bbox_to_anchor=(.5,-.055),ncol=2,frameon=False,fontsize=8,title_fontsize=8,handlelength=1.25,columnspacing=.8,labelspacing=.3)
fig.suptitle('Coconino County, Arizona | mapped road-line concentration by census tract',x=.5,y=.965,fontsize=18,fontweight='bold')
fig.text(.5,.915,'39 tracts • all supplied county-tagged road-layer MTFCC classes • not traffic volume, access, or safety risk',ha='center',fontsize=10,color='#35424a')
fig.text(.5,.075,'Line length is a dissolved unique footprint (overlapping source lines counted once); roads on shared tract boundaries are split equally. Source files: roads_az.gpkg and tracts_az.gpkg (vintage not supplied).',ha='center',fontsize=8.2,color='#35424a')
fig.text(.5,.045,'Density uses Census ALAND (land area); both panels use independent 5-class quantiles. Tract shading only—no population or vehicle exposure denominator.',ha='center',fontsize=8.2,color='#35424a')
fig.savefig(os.path.join(WS,'coconino_road_map.png'),dpi=240,bbox_inches='tight',facecolor='white')
plt.close(fig)
print('wrote PNG and CSV',os.path.getsize(os.path.join(WS,'coconino_road_map.png')),os.path.getsize(csv_path))
print('totals',len(metrics),'network_km',round(network.length/1000,2),'land_km2',round(metrics.land_area_km2.sum(),2),'area-weighted density',round(metrics.mapped_line_km.sum()/metrics.land_area_km2.sum(),3))
print('density breaks',bd,'total breaks',bt)
print('rank corr',metrics.mapped_line_km.corr(metrics.mapped_line_density_km_per_land_km2,method='spearman'))
print('top density',metrics.nlargest(5,'mapped_line_density_km_per_land_km2')[['GEOID','NAME','mapped_line_km','mapped_line_density_km_per_land_km2']].to_dict('records'))
print('top total',metrics.nlargest(5,'mapped_line_km')[['GEOID','NAME','mapped_line_km','mapped_line_density_km_per_land_km2']].to_dict('records'))
