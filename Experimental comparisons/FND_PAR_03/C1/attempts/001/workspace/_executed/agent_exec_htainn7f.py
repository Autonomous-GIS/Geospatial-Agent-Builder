import os, math, json, platform, warnings
import geopandas as gpd, pandas as pd, numpy as np, shapely
from scipy.stats import rankdata, spearmanr
from shapely.geometry import Polygon
from pyproj import CRS

workspace=os.environ['AGENT_WORKSPACE']; os.makedirs(workspace,exist_ok=True)
src=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
allg=gpd.read_file(src)
fl=allg.loc[allg['STATEFP'].astype(str)=='12'].copy().to_crs('EPSG:3086').reset_index(drop=True)
if len(fl)!=67 or fl.GEOID.nunique()!=67: raise ValueError('Expected 67 unique Florida counties')
if fl.crs is None or fl.crs.is_geographic: raise ValueError('Projected CRS required')
if not fl.geometry.is_valid.all() or fl.geometry.is_empty.any(): raise ValueError('Invalid/empty source geometries')

metric_defs={
 'circularity': ('4*pi*area/perimeter^2', 'low'),
 'solidity': ('area/convex_hull_area', 'low'),
 'rotated_rect_fill': ('area/minimum_rotated_rectangle_area', 'low'),
 'elongation': ('long_side/short_side of minimum rotated rectangle', 'high'),
 'perimeter_convexity': ('convex_hull_perimeter/perimeter', 'low'),
 'bbox_fill': ('area/axis_aligned_bbox_area', 'low'),
}
core=['circularity','solidity','rotated_rect_fill','elongation','perimeter_convexity']
def measure(geom):
    a=geom.area; p=geom.length; hull=geom.convex_hull; rect=geom.minimum_rotated_rectangle
    if a<=0 or p<=0 or rect.geom_type!='Polygon': raise ValueError('Degenerate geometry')
    cs=list(rect.exterior.coords)[:-1]
    if len(cs)!=4: raise ValueError('Could not determine min rectangle sides')
    sides=[math.hypot(cs[(i+1)%4][0]-cs[i][0],cs[(i+1)%4][1]-cs[i][1]) for i in range(4)]
    w=geom.bounds[2]-geom.bounds[0]; h=geom.bounds[3]-geom.bounds[1]
    return {'area_km2':a/1e6,'perimeter_km':p/1000,
        'circularity':4*math.pi*a/(p*p), 'solidity':a/hull.area,
        'rotated_rect_fill':a/rect.area,'elongation':max(sides)/min(sides),
        'perimeter_convexity':hull.length/p,'bbox_fill':a/(w*h)}

scenarios={
 '3086_raw': list(fl.geometry),
 '5070_raw': list(fl.to_crs('EPSG:5070').geometry),
 '3086_simplify_250m': [x.simplify(250,preserve_topology=True) for x in fl.geometry],
 '3086_simplify_1000m': [x.simplify(1000,preserve_topology=True) for x in fl.geometry],
}
records=[]
for scenario,geoms in scenarios.items():
    if any(x.is_empty or not x.is_valid for x in geoms): raise ValueError('Scenario geometry invalid/empty')
    for ix,geom in enumerate(geoms):
        m=measure(geom)
        for metric,(formula,direction) in metric_defs.items():
            records.append({'GEOID':fl.loc[ix,'GEOID'],'NAME':fl.loc[ix,'NAME'],'scenario':scenario,
                'metric':metric,'raw_value':m[metric],'core_metric':metric in core,'rank_direction':direction})
long=pd.DataFrame(records)
# Rank per metric; 1 = greatest geometric challenge under stated direction.
long['challenge_rank']=np.nan
for (s,metric),idx in long.groupby(['scenario','metric']).groups.items():
    d=metric_defs[metric][1]
    vals=long.loc[idx,'raw_value'].to_numpy()
    long.loc[idx,'challenge_rank']=rankdata(-vals if d=='high' else vals,method='average')
long['rank_percentile']=(len(fl)-long['challenge_rank'])/(len(fl)-1)
core_long=long[long.core_metric].copy()
composite=(core_long.groupby(['scenario','GEOID']).challenge_rank.mean().rename('scenario_mean_core_rank').reset_index())
composite['scenario_composite_rank']=composite.groupby('scenario').scenario_mean_core_rank.rank(method='average',ascending=True)
# Sensitivity summaries based on composite ordinal ranks, not a cardinal difficulty score.
base=composite[composite.scenario=='3086_raw'].set_index('GEOID').scenario_composite_rank
summary=composite.groupby('GEOID').scenario_composite_rank.agg(['mean','min','max','std']).rename(columns={'mean':'mean_scenario_rank','min':'min_scenario_rank','max':'max_scenario_rank','std':'sd_scenario_rank'})
summary['baseline_composite_rank']=base
summary['rank_shift_vs_baseline']=summary['mean_scenario_rank']-summary['baseline_composite_rank']
summary['top10_scenarios']=composite.assign(top10=composite.scenario_composite_rank<=10).groupby('GEOID').top10.sum().astype(int)
summary['stable_overall_rank']=summary['mean_scenario_rank'].rank(method='average',ascending=True)
# Add composite summaries to every long row.
long=long.merge(composite,on=['scenario','GEOID'],how='left').merge(summary.reset_index(),on='GEOID',how='left')
long=long.sort_values(['GEOID','scenario','metric']).reset_index(drop=True)
# baseline metrics and ranks for GPKG
base_metrics=pd.DataFrame([measure(x) for x in scenarios['3086_raw']])
for metric in metric_defs:
    arr=base_metrics[metric].to_numpy(); direction=metric_defs[metric][1]
    base_metrics[metric+'_rank']=rankdata(-arr if direction=='high' else arr,method='average')
base_core=(core_long[core_long.scenario=='3086_raw'].groupby('GEOID').challenge_rank.mean())
base_metrics['base_mean_core_rank']=fl.GEOID.map(base_core)
base_metrics['base_composite_rank']=fl.GEOID.map(base.set_axis(base.index))
base_metrics['sens_mean_rank']=fl.GEOID.map(summary.mean_scenario_rank)
base_metrics['sens_min_rank']=fl.GEOID.map(summary.min_scenario_rank)
base_metrics['sens_max_rank']=fl.GEOID.map(summary.max_scenario_rank)
base_metrics['sens_sd_rank']=fl.GEOID.map(summary.sd_scenario_rank)
base_metrics['rank_shift']=fl.GEOID.map(summary.rank_shift_vs_baseline)
base_metrics['stable_rank']=fl.GEOID.map(summary.stable_overall_rank)
base_metrics['top10_scen']=fl.GEOID.map(summary.top10_scenarios)
for c in base_metrics.columns:
    if c not in fl.columns: fl[c]=base_metrics[c].values
# save CSV; preserve 67 counties x scenarios x indicators.
csv_path=os.path.join(workspace,'county_shape_sensitivity.csv')
long.to_csv(csv_path,index=False,float_format='%.8g')
gpkg_path=os.path.join(workspace,'screening.gpkg')
if os.path.exists(gpkg_path): os.remove(gpkg_path)
fl.to_file(gpkg_path,layer='county_screening',driver='GPKG',index=False)
print('wrote',csv_path,os.path.getsize(csv_path),gpkg_path,os.path.getsize(gpkg_path))
# summarize stability
summ=[]
for s,sub in composite.groupby('scenario'):
    r=sub.set_index('GEOID').scenario_composite_rank.reindex(base.index)
    top=set(r.nsmallest(10).index); btop=set(base.nsmallest(10).index)
    summ.append((s,float(spearmanr(base,r).statistic),len(top&btop),len(top|btop),round(len(top&btop)/len(top|btop),3)))
print('scenario stability (scenario, spearman vs base, top10 overlap count, union, jaccard):',summ)
print('top baseline',fl[['NAME','base_composite_rank']].sort_values('base_composite_rank').head(12).to_dict('records'))
print('top stable',fl[['NAME','stable_rank','top10_scen','sens_min_rank','sens_max_rank']].sort_values('stable_rank').head(12).to_dict('records'))
print('rank shift extremes',fl[['NAME','rank_shift']].assign(abs=lambda d:d.rank_shift.abs()).sort_values('abs',ascending=False).head(8).drop(columns='abs').to_dict('records'))
print('composite range', summary[['min_scenario_rank','max_scenario_rank','sd_scenario_rank']].agg(['mean','max']).to_dict())
print('metric pairwise baseline spear')
wide=long[(long.scenario=='3086_raw') & long.core_metric].pivot(index='GEOID',columns='metric',values='challenge_rank')
print(wide.corr(method='spearman').round(2).to_string())
print('geom summary',fl.geom_type.value_counts().to_dict(),'sourceCRS',allg.crs,'CRS units',CRS.from_user_input(fl.crs).axis_info[0].unit_name,'versions',gpd.__version__,shapely.__version__)
