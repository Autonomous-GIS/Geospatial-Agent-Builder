import os, json, csv
from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.ops import transform, unary_union
from shapely.validation import make_valid
from pyproj import Transformer, datadir
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
os.environ['PROJ_DATA']=datadir.get_data_dir()
f=gpd.read_file(D/'D02_regional.gpkg'); t=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
tf=Transformer.from_crs(4326,5070,always_xy=True); tt=Transformer.from_crs(4269,5070,always_xy=True)
lan=f[f.DFIRM_ID=='42071C'].copy()
lan.geometry=lan.geometry.apply(lambda x: transform(tf.transform,x if x.is_valid else make_valid(x)))
t.geometry=t.geometry.apply(lambda x: transform(tt.transform,x if x.is_valid else make_valid(x)))
sfha=unary_union(lan.loc[lan.FLD_ZONE.isin(['A','AE']),'geometry'].tolist())
rows=[]
for _,r in t.iterrows():
 ar=r.geometry.area; intersect_area=r.geometry.intersection(sfha).area
 rows.append({'GEOID':r.GEOID,'population_2020_tract_total':int(r.P1_001N),'A_AE_area_km2':intersect_area/1e6,'tract_area_km2':ar/1e6,'A_AE_fraction_of_tract_area':intersect_area/ar if ar else 0})
with (W/'lancaster_tract_effective_A_AE_overlap.csv').open('w',newline='') as out:
 w=csv.DictWriter(out,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
# map, limited to Lancaster Census tract reporting area
fig,ax=plt.subplots(figsize=(9,9))
tracts=gpd.GeoSeries(t.geometry,crs='EPSG:5070')
tracts.plot(ax=ax,facecolor='#f8f7f3',edgecolor='#b8b8b8',linewidth=.35)
# X is shown as a low-contrast context layer; A/AE are the mapped higher-risk classes
x=lan[lan.FLD_ZONE=='X']
if len(x): gpd.GeoSeries(x.geometry,crs='EPSG:5070').plot(ax=ax,color='#c9d8e8',edgecolor='none',alpha=.55)
sa=lan[lan.FLD_ZONE.isin(['A','AE'])]
gpd.GeoSeries(sa.geometry,crs='EPSG:5070').plot(ax=ax,color='#d95f0e',edgecolor='none',alpha=.8)
tracts.boundary.plot(ax=ax,color='#555555',linewidth=.28)
# layers plotted in order: expose informative legend manually
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor='#d95f0e',label='Mapped A / AE zones'),Patch(facecolor='#c9d8e8',label='Mapped X zones'),Patch(facecolor='#f8f7f3',edgecolor='#888',label='2020 census-tract boundaries')],loc='lower left',frameon=True,fontsize=9)
ax.set_title('Effective flood-hazard zones in Lancaster County, PA\nMapped zones are not observed Hurricane Ida (2021) inundation',fontsize=13,pad=14)
ax.set_axis_off(); ax.set_aspect('equal')
fig.text(.5,.025,'Sources: supplied D02_regional.gpkg (DFIRM_ID 42071C) and lancaster_2020_population_tracts.gpkg.\nA/AE/X zone overlay for geographic screening only; source map effective date is not present in attributes.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.07,1,1])
fig.savefig(W/'lancaster_effective_flood_zones_screening.png',dpi=200,bbox_inches='tight')
print('Saved PNG and CSV.')
print('PNG', (W/'lancaster_effective_flood_zones_screening.png').stat().st_size,'bytes','CSV rows',len(rows))