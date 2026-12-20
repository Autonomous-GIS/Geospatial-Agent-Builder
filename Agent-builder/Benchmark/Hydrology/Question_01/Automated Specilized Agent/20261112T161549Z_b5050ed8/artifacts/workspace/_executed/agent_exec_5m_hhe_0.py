import os, json, math
from pathlib import Path
import geopandas as gpd, pandas as pd, rasterio, pyproj
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from shapely.geometry import box
from shapely.ops import transform
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
h_all=gpd.read_file(D/'H02_regional.gpkg'); pt=gpd.read_file(D/'conestoga_outlet.gpkg')
h12=h_all[h_all.huc12.notna()].copy(); h8=h_all[h_all.huc8.notna()].copy()
target='020503061107'; upstream={target}
while True:
    new=set(h12.loc[h12.tohuc.isin(upstream),'huc12'])
    if new <= upstream: break
    upstream |= new
sel=h12[h12.huc12.isin(upstream)].copy()
ctx=h12[h12.huc8.fillna(h12.huc12.str[:8])=='02050306'].copy()
# Ensure outlet position is in target and parent HUC8
point=pt.geometry.iloc[0]
assert sel[sel.huc12==target].geometry.iloc[0].covers(point)
assert h8[h8.huc8=='02050306'].geometry.iloc[0].covers(point)
# Project and compute footprint coverage
with rasterio.open(D/'H01_lancaster_dem.tif') as ds:
    b=ds.bounds; dem_crs=ds.crs; dem_res=ds.res; shape=(ds.height,ds.width)
    transformer=pyproj.Transformer.from_crs(dem_crs,'EPSG:4326',always_xy=True)
    corners=[transformer.transform(b.left,b.bottom),transformer.transform(b.right,b.top)]
    dem_poly=box(b.left,b.bottom,b.right,b.top)
    sel_proj=sel.to_crs(dem_crs)
    union_proj=sel_proj.geometry.union_all()
    frac_in=union_proj.intersection(dem_poly).area/union_proj.area
    union_geom=sel.geometry.union_all()
    # carry DEM footprint into WGS84
    dem_wgs=transform(transformer.transform,dem_poly)
    area_geom=union_proj.area/1e6
# attributes and relevant HUC8
area_attr=float(sel.areasqkm.sum())
parent=float(h8.loc[h8.huc8=='02050306','areasqkm'].iloc[0])
# Topology completeness in supplied records: selected terminal links outside group only at its downstream side
upstream_links=set(sel.tohuc.dropna())
# Compute area listed across all HUC12 per parent HUC
h12['parent8']=h12.huc12.str[:8]
totals=h12.groupby('parent8').areasqkm.sum()
coverage=float(totals['02050306']/parent)
# overlap check of selected units
area_sum_geom=sel_proj.geometry.area.sum()/1e6
print('selected count',len(sel),'target contains point',True)
print('area attrs km2',round(area_attr,2),'geometric union km2',round(area_geom,2),'mi2',round(area_attr/2.58999,1))
print('parent huc8 km2',parent,'share group',round(area_attr/parent*100,1),'huc12 records sum / huc8',round(coverage*100,1),'n huc12 in parent',len(ctx))
print('DEM',dem_crs,shape,dem_res,'footprint covers fraction union',round(frac_in*100,1),'outside',round((1-frac_in)*100,1))
print('units')
print(sel[['huc12','name','tohuc','areasqkm']].sort_values('huc12').to_string(index=False))
print('huc8 available')
print(h8[['huc8','name','areasqkm']].to_string(index=False))
# Save selected unit lineages and merged group as GPKG, plus flat CSV
out=W/'conestoga_wbd_upstream_units.gpkg'
if out.exists(): out.unlink()
sel[['huc12','name','tohuc','areasqkm','geometry']].to_file(out,layer='upstream_huc12_units',driver='GPKG')
merged=gpd.GeoDataFrame([{'unit_count':len(sel),'target_huc12':target,'areasqkm_attribute_sum':area_attr,'geometry':union_geom}],crs=sel.crs)
merged.to_file(out,layer='unit_union_not_site_delineation',driver='GPKG',mode='a')
sel[['huc12','name','tohuc','areasqkm']].sort_values('huc12').to_csv(W/'conestoga_wbd_upstream_units.csv',index=False)
# map: HUC8 overview + local HUC12 relationship
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(15,8),gridspec_kw={'width_ratios':[0.9,1.25]})
fig.suptitle('Conestoga River outlet: mapped hydrologic units are not an outlet delineation',fontsize=15,fontweight='bold',y=.97)
# left overview
h8plot=h8.copy(); h8plot['focus']=h8plot.huc8=='02050306'
h8plot[h8plot.focus].plot(ax=ax1,facecolor='#d9eaf5',edgecolor='#314b5c',linewidth=1.5)
h8plot[~h8plot.focus].plot(ax=ax1,facecolor='#eeeeee',edgecolor='#777777',linewidth=1.0)
# all huc12 outlines for local context
h12.plot(ax=ax1,facecolor='none',edgecolor='#939da3',linewidth=.35,alpha=.8)
sel.plot(ax=ax1,facecolor='#68b9c6',edgecolor='#137286',linewidth=.65,alpha=.75)
sel[sel.huc12==target].plot(ax=ax1,facecolor='#f3ac50',edgecolor='#923f12',linewidth=1.5)
pt.plot(ax=ax1,color='#c51b29',marker='*',markersize=145,edgecolor='white',linewidth=.6,zorder=8)
for _,r in h8.iterrows():
    x,y=r.geometry.representative_point().coords[0]
    ax1.text(x,y,r.huc8+'\n'+r['name'],ha='center',va='center',fontsize=7,color='#263238',bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none',alpha=.7))
ax1.set_title('Regional reference units (HUC8)',fontsize=11)
ax1.set_xlabel('Longitude'); ax1.set_ylabel('Latitude')
ax1.set_aspect('equal',adjustable='datalim'); ax1.grid(alpha=.18)
ax1.text(.02,.02,'Only HUC8 02050306 contains the outlet;\nits 6,439 km² is much broader than the tributary watershed.',transform=ax1.transAxes,fontsize=8,va='bottom',bbox=dict(fc='white',alpha=.85,ec='#cccccc'))
# right local context and topology-derived group
ctx.plot(ax=ax2,facecolor='#eeeeee',edgecolor='#8b969c',linewidth=.65)
sel[sel.huc12!=target].plot(ax=ax2,facecolor='#77c4d0',edgecolor='#0c7182',linewidth=.85,alpha=.8)
sel[sel.huc12==target].plot(ax=ax2,facecolor='#f3ac50',edgecolor='#923f12',linewidth=1.5)
# emphasize aggregate outer edge as dashed, not imply observed outlet delineation
outline=gpd.GeoSeries([union_geom],crs=sel.crs).boundary
outline.plot(ax=ax2,color='#064e5b',linewidth=2.0,linestyle=(0,(4,2)),zorder=5)
# DEM extent (partial coverage) dashed ochre
geopd_dem=gpd.GeoSeries([dem_wgs],crs='EPSG:4326')
geopd_dem.boundary.plot(ax=ax2,color='#d27b00',linewidth=1.5,linestyle=':',zorder=6)
pt.plot(ax=ax2,color='#c51b29',marker='*',markersize=180,edgecolor='white',linewidth=.7,zorder=9)
# local labels codes (six-digit suffix) with text halo
import matplotlib.patheffects as pe
for _,r in sel.iterrows():
    p=r.geometry.representative_point()
    label=r.huc12[-6:]
    ax2.text(p.x,p.y,label,ha='center',va='center',fontsize=7,color='#102a32',path_effects=[pe.withStroke(linewidth=2,foreground='white')],zorder=7)
# local extent based on selection plus a little context
minx,miny,maxx,maxy=sel.total_bounds
padx=(maxx-minx)*.12; pady=(maxy-miny)*.12
ax2.set_xlim(minx-padx,maxx+padx); ax2.set_ylim(miny-pady,maxy+pady)
ax2.set_title('HUC12 topology linked upstream to the outlet unit',fontsize=11)
ax2.set_xlabel('Longitude'); ax2.set_ylabel('Latitude'); ax2.set_aspect('equal',adjustable='box'); ax2.grid(alpha=.18)
legend=[Patch(facecolor='#eeeeee',edgecolor='#8b969c',label='Other supplied HUC12 context'),Patch(facecolor='#77c4d0',edgecolor='#0c7182',label='12 upstream HUC12s (TOHUC chain)'),Patch(facecolor='#f3ac50',edgecolor='#923f12',label='Outlet-containing HUC12 020503061107'),Line2D([0],[0],color='#064e5b',lw=2,ls=(0,(4,2)),label='Union of 13 mapped units (not site delineation)'),Line2D([0],[0],color='#d27b00',lw=1.5,ls=':',label='Lancaster DEM footprint (partial)')]
ax2.legend(handles=legend,loc='lower left',fontsize=7.2,framealpha=.95)
ax2.text(.98,.02,'Codes are final 6 HUC digits. The point is station 01576500.\nDEM footprint covers only %.1f%% of the mapped unit union.'%(frac_in*100),transform=ax2.transAxes,ha='right',va='bottom',fontsize=7.4,bbox=dict(fc='white',alpha=.9,ec='#cccccc'))
fig.text(.5,.015,'WBD unit grouping is a unit-scale drainage approximation. No complete outlet-specific watershed boundary is supplied or delineated.',ha='center',fontsize=9,fontweight='bold')
plt.tight_layout(rect=[0,.04,1,.94])
mapfile=W/'conestoga_hydrologic_units_assessment.png'
fig.savefig(mapfile,dpi=200,bbox_inches='tight'); plt.close(fig)
# task state
state={'objective':'Assess supplied hydrologic reference units relevant to drainage at the Conestoga River outlet and whether available boundaries establish complete upstream contributing area; provide map-based distinction from an outlet-specific watershed.','definitions':{'outlet':'USGS station 01576500 point at 40.050097 N, -76.277181 W from conestoga_outlet.gpkg','reference_units':'WBD-origin HUC8 and HUC12 polygons in H02_regional.gpkg','outlet_specific_watershed':'Area draining to the station outlet; not synonymous with its containing HUC8/HUC12 polygon or a union of reference units'},'selected_method':'Spatial containment test for outlet; recursive TOHUC tracing to identify supplied HUC12 units whose downstream chain reaches the outlet-containing HUC12; compare area attributes and mapped geometry; inspect DEM extent for completeness; do not delineate from an incomplete DEM.','required_inputs':[{'path':'data/conestoga_outlet.gpkg','provenance':'provided; station point, source note says USGS NWIS reported station coordinates','units':'EPSG:4326'}, {'path':'data/H02_regional.gpkg','provenance':'provided; WBD attributed HUC8/HUC12 polygons; EPSG:4326'}, {'path':'data/H01_lancaster_dem.tif','provenance':'provided DEM','units':'EPSG:26918; 10.0003 m cells'}],'verified_evidence':[{'finding':'Outlet contained by HUC8 02050306 Lower Susquehanna and HUC12 020503061107 Lower Conestoga River','evidence':'geometric covers tests; station point'}, {'finding':'Recursive TOHUC graph identifies 13 supplied HUC12s draining to outlet-containing unit','evidence_path':'Workspace/conestoga_wbd_upstream_units.csv'}, {'finding':'13 HUC12 attributes sum to 1230.41 km2 (475.1 mi2); geometric union is 1229.76 km2','evidence_path':'Workspace/conestoga_wbd_upstream_units.gpkg'}, {'finding':'HUC8 area attribute 6439.24 km2; supplied HUC12 area sum under 02050306 is 3551.32 km2, 55.1% of HUC8 area','evidence':'H02_regional attributes'}, {'finding':'DEM 10 m, EPSG:26918; extent intersects 81.4% of union geometry; 18.6% outside','evidence':'raster bounds and projected polygon overlay'}],'completed_operations':['Inspected vector schemas, source labels, geometry types, CRS, and DEM metadata','Tested station point containment in WBD units','Traced upstream HUC12 topology through TOHUC links','Calculated unit areas and union geometry; checked DEM spatial coverage','Created assessment map and CSV/GPKG artifacts'],'unresolved_assumptions':['The supplied HUC12 set may be incomplete at HUC8 scale; no completeness manifest or independent mapped stream topology supplied','TOHUC-linked HUC12 grouping is a mapped-unit approximation, not a station-specific delineation','The DEM footprint is incomplete for the mapped upstream unit aggregate; no full DEM watershed analysis is valid from this raster alone','Outlet coordinate has not been independently checked against current channel location/independent hydrography'], 'validation_gates':['Outlet containment passes for HUC8 02050306 and HUC12 020503061107','TOHUC recursion closes across all supplied upstream units; selected group is a topological unit aggregation','Do not claim a complete terrain-derived watershed because DEM covers only 81.4% of HUC12 union and no stream enforcement/independent checks performed','Map visually inspect before delivery'], 'next_action':'Inspect generated map; then report relevant units and conditional completeness conclusion.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('artifacts',mapfile,out,W/'conestoga_wbd_upstream_units.csv')
