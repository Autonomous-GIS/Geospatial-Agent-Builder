import geopandas as gpd, pandas as pd, numpy as np, math, os, json, shapely, pyproj
from pathlib import Path
from pyproj import Geod
from scipy.stats import spearmanr, kendalltau
base=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
source=gpd.read_file(base)
f=source[source['STATEFP'].astype(str).str.zfill(2)=='12'].copy().sort_values('GEOID').reset_index(drop=True)
# Input quality gates
assert len(f)==67 and f['GEOID'].nunique()==67 and f.geometry.notna().all() and (~f.geometry.is_empty).all()
assert f.geometry.is_valid.all() and set(f.geom_type).issubset({'Polygon','MultiPolygon'})
assert (f['GEOID'].astype(str)==f['id'].astype(str)).all()
work=f.to_crs('EPSG:3086'); alt=f.to_crs('EPSG:5070')
def shape_index(geom): return float(geom.length/(4*math.sqrt(geom.area))) if geom.area>0 else np.nan
def elongation(geom):
 r=geom.minimum_rotated_rectangle
 if r.geom_type!='Polygon' or r.area<=0: return np.nan
 c=list(r.exterior.coords); sides=[math.hypot(c[i+1][0]-c[i][0],c[i+1][1]-c[i][1]) for i in range(4)]
 return max(sides)/min(sides) if min(sides)>0 else np.nan
out=pd.DataFrame({
 'GEOID':f.GEOID.astype(str),'NAME':f.NAME,'STATEFP':f.STATEFP.astype(str),'COUNTYFP':f.COUNTYFP.astype(str),'LSAD':f.LSAD,
 'CENSUSAREA_sqmi_input':pd.to_numeric(f.CENSUSAREA),
 'area_km2_3086':work.geometry.area/1e6,'perimeter_km_3086':work.geometry.length/1000,
 'component_count':[len(g.geoms) if g.geom_type=='MultiPolygon' else 1 for g in f.geometry],
 'hole_count':[sum(len(poly.interiors) for poly in g.geoms) if g.geom_type=='MultiPolygon' else len(g.interiors) for g in f.geometry]
})
# Primary and sensitivity scenarios, all scores high=more perimeter complexity relative to size
scores={
 'si_3086':np.array([shape_index(g) for g in work.geometry]),
 'si_5070':np.array([shape_index(g) for g in alt.geometry]),
}
geod=Geod(ellps='WGS84'); gs=[]; ga=[]; gp=[]
for geom in f.geometry:
 a,p=geod.geometry_area_perimeter(geom); a,p=abs(float(a)),abs(float(p)); ga.append(a);gp.append(p);gs.append(p/(4*math.sqrt(a)) if a>0 else np.nan)
scores['si_geodesic']=np.array(gs)
for tol,key in [(500,'si_simplify500m'),(2000,'si_simplify2000m')]:
 scores[key]=np.array([shape_index(g.simplify(tol,preserve_topology=True)) for g in work.geometry])
for key,v in scores.items():
 out[key+'_score']=v
 out[key+'_rank']=pd.Series(v).rank(ascending=False,method='min').astype(int)
out['elongation_mrr_3086']=[elongation(g) for g in work.geometry]
out['elongation_rank']=out.elongation_mrr_3086.rank(ascending=False,method='min').astype(int)
out['perimeter_area_km_inv']=work.geometry.length/work.geometry.area*1000
out['perimeter_area_rank']=out.perimeter_area_km_inv.rank(ascending=False,method='min').astype(int)
rankcols=[key+'_rank' for key in scores]
out['rank_min_5_scenarios']=out[rankcols].min(axis=1).astype(int)
out['rank_max_5_scenarios']=out[rankcols].max(axis=1).astype(int)
out['rank_range_5_scenarios']=out.rank_max_5_scenarios-out.rank_min_5_scenarios
out['top10_count_5_scenarios']=(out[rankcols]<=10).sum(axis=1).astype(int)
# Keep rank and geometry rows aligned by GEOID, and attach the same output attributes to the projected original feature geometries
joined=work.merge(out,on=['GEOID','NAME','STATEFP','COUNTYFP','LSAD'],how='left',validate='one_to_one')
assert len(joined)==67 and joined['GEOID'].is_unique and joined['si_3086_rank'].notna().all()
# Output files
csv_path=ws/'county_shape_sensitivity.csv'; gpkg_path=ws/'screening.gpkg'
out.sort_values(['si_3086_rank','GEOID']).to_csv(csv_path,index=False,float_format='%.10g')
joined.to_file(gpkg_path,layer='fl_county_shape_screen',driver='GPKG',index=False)
# Re-read for spatial persistence validation
reread=gpd.read_file(gpkg_path,layer='fl_county_shape_screen')
assert len(reread)==67 and reread.GEOID.nunique()==67 and reread.crs.to_epsg()==3086
assert reread.geometry.is_valid.all() and set(reread.geom_type).issubset({'Polygon','MultiPolygon'})
assert np.allclose(reread['si_3086_score'],out['si_3086_score'],rtol=1e-9)
assert np.array_equal(reread['si_3086_rank'].to_numpy(),out['si_3086_rank'].to_numpy())
# Sensitivity summary values
base_rank=out['si_3086_rank']; sens=[]
for key,v in scores.items():
 r=out[key+'_rank']; top_overlap=len(set(out.loc[base_rank<=10,'GEOID'])&set(out.loc[r<=10,'GEOID']))
 sens.append((key,float(spearmanr(base_rank,r).statistic),float(kendalltau(base_rank,r).statistic),top_overlap,int((r-base_rank).abs().max()),float((r-base_rank).abs().mean())))
elong_rho=float(spearmanr(base_rank,out.elongation_rank).statistic)
pa_rho=float(spearmanr(base_rank,out.perimeter_area_rank).statistic)
common10=set(out.loc[base_rank<=10,'NAME'])
for key in scores: common10 &= set(out.loc[out[key+'_rank']<=10,'NAME'])
print('outputs',csv_path.stat().st_size,gpkg_path.stat().st_size,'roundtrip',len(reread),'EPSG',reread.crs.to_epsg())
print('counties/multipart/holes',len(f),(f.geom_type=='MultiPolygon').sum(),sum(out.hole_count))
print('stability',sens)
print('common_top10',sorted(common10),'elong rho',elong_rho,'P/A rho',pa_rho)
print('baseline top12',out.sort_values('si_3086_rank')[['NAME','si_3086_rank','si_3086_score','rank_min_5_scenarios','rank_max_5_scenarios','top10_count_5_scenarios']].head(12).to_dict('records'))
