import os, math
import geopandas as gpd
import pandas as pd
import numpy as np
import shapely
from scipy.stats import spearmanr

src=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
out=os.environ['AGENT_WORKSPACE']
os.makedirs(out,exist_ok=True)
fl=gpd.read_file(src)
fl=fl[fl['STATEFP'].astype(str)=='12'].copy().to_crs('EPSG:3086').reset_index(drop=True)
assert len(fl)==67 and fl['GEOID'].nunique()==67 and fl.geometry.is_valid.all()

def get_metrics(geom):
    area=geom.area
    perimeter=geom.length
    rect=geom.minimum_rotated_rectangle
    coords=list(rect.exterior.coords)
    sides=sorted([math.hypot(coords[i+1][0]-coords[i][0],coords[i+1][1]-coords[i][1]) for i in range(4)],reverse=True)
    circle=shapely.minimum_bounding_circle(geom)
    return {
      'area_km2':area/1_000_000,
      'perimeter_km':perimeter/1_000,
      'perimeter_compactness':perimeter**2/(4*math.pi*area),
      'convex_hull_ratio':geom.convex_hull.area/area,
      'elongation_ratio':sides[0]/sides[1] if sides[1] else np.nan,
      'inverse_reock':circle.area/area,
    }
rows=[get_metrics(x) for x in fl.geometry]
df=pd.DataFrame(rows)
df.insert(0,'county',fl['NAME'].astype(str))
df.insert(0,'GEOID',fl['GEOID'].astype(str))
df.insert(2,'county_fips',fl['COUNTYFP'].astype(str).str.zfill(3))
metrics=['perimeter_compactness','convex_hull_ratio','elongation_ratio','inverse_reock']
for c in metrics:
    df['rank_'+c]=df[c].rank(method='average',ascending=False)
# Perimeter compactness only, recalculated on alternate boundary generalizations.
for tolerance,label in [(250,'250m'),(1000,'1000m')]:
    vals=[get_metrics(geom.simplify(tolerance,preserve_topology=True))['perimeter_compactness'] for geom in fl.geometry]
    df['perimeter_compactness_'+label]=vals
    df['rank_perimeter_'+label]=pd.Series(vals).rank(method='average',ascending=False)
rankcols=['rank_'+x for x in metrics]
df['median_metric_rank']=df[rankcols].median(axis=1)
df['mean_metric_rank']=df[rankcols].mean(axis=1)
df['metric_rank_sd']=df[rankcols].std(axis=1,ddof=0)
df['metric_rank_min']=df[rankcols].min(axis=1)
df['metric_rank_max']=df[rankcols].max(axis=1)
df['metric_rank_range']=df['metric_rank_max']-df['metric_rank_min']
df['top_quartile_metric_count']=(df[rankcols]<=17).sum(axis=1).astype(int)
df['screening_rank']=df['median_metric_rank'].rank(method='min',ascending=True).astype(int)
df['perimeter_simplification_rank_range']=df[['rank_perimeter_compactness','rank_perimeter_250m','rank_perimeter_1000m']].max(axis=1)-df[['rank_perimeter_compactness','rank_perimeter_250m','rank_perimeter_1000m']].min(axis=1)
# Ordered CSV, retain rank ties as tied positions.
df=df.sort_values(['screening_rank','county'],kind='stable').reset_index(drop=True)
csv_path=os.path.join(out,'county_shape_sensitivity.csv')
df.to_csv(csv_path,index=False,float_format='%.6f')
# GeoPackage layer with the same screening attributes and projected county polygons.
gdf=fl[['geometry']].copy()
for c in df.columns:
    # map attributes back by GEOID, not current screening sort order
    gdf[c]=fl['GEOID'].astype(str).map(df.set_index('GEOID')[c])
gpkg_path=os.path.join(out,'screening.gpkg')
if os.path.exists(gpkg_path): os.remove(gpkg_path)
gdf.to_file(gpkg_path,layer='florida_counties',driver='GPKG')
# concise observed stability and interpretation notes
score_ranks=df.set_index('GEOID')[rankcols]
corr=score_ranks.corr(method='spearman')
perim_base=df['rank_perimeter_compactness']
perim250=df['rank_perimeter_250m']
perim1000=df['rank_perimeter_1000m']
rank_range=df['metric_rank_range']
quartile_sets={c:set(df.loc[df['rank_'+c]<=17,'GEOID']) for c in metrics}
q_inter=[len(quartile_sets[a]&quartile_sets[b]) for i,a in enumerate(metrics) for b in metrics[i+1:]]
ranktop=df.nsmallest(10,'screening_rank')[['county','screening_rank','median_metric_rank','metric_rank_range','top_quartile_metric_count']]
all_corr=[corr.iloc[i,j] for i in range(4) for j in range(i+1,4)]
md=f'''# Florida county shape screening: assumptions and interpretation

## Purpose and scope

This is a **geographic-shape-only screening indicator** for possible service-delivery friction, not a measure or prediction of actual service access, cost, response time, or need. It compares the 67 Florida county polygons selected from the supplied `counties.geojson` by state FIPS `12`. The input has no documented vintage/scale metadata in the file, so no more specific source-date claim is made.

The screening assumes that, all else equal, a less compact, more indented, or more elongated county footprint could pose additional logistical challenges. That is only a hypothesis. County area, population distribution, road/ferry networks, bridges, travel time, water barriers, service locations, and cross-county service arrangements are not modeled. In particular, shape cannot establish that delivery is difficult; do not use these ranks for funding, performance evaluation, or resource allocation without operational data and local validation.

## Processing and definitions

- Filter on `STATEFP == 12`; preserve one record per county GEOID (67 unique counties).
- Reproject polygon geometry from the input CRS (CRS84 longitude/latitude) to **EPSG:3086, NAD83 / Florida GDL Albers** before calculating planar area, perimeter, and lengths. The GeoPackage geometries are stored in EPSG:3086. The input geometries were valid and non-empty; no geometry repair was needed.
- Calculate four dimensionless shape-burden scores on the supplied, unsimplified geometry. For every metric, **larger score means more shape burden**, and metric rank 1 is the highest score / screening extreme:
  1. `perimeter_compactness` = perimeter² / (4π × area); 1 is circular, higher values indicate more perimeter relative to area.
  2. `convex_hull_ratio` = convex-hull area / county area; 1 is convex, higher values indicate more indentation/concavity.
  3. `elongation_ratio` = long / short side of the minimum-area rotated bounding rectangle; higher indicates greater elongation.
  4. `inverse_reock` = area of the minimum enclosing circle / county area; larger indicates a less circle-filling shape.
- Polygon area and boundary length include the geometry's multipart components and any interior rings as represented in the source. Scores are shape descriptors, not normalized by county size or population.
- `median_metric_rank` is the median of the four metric ranks, used as a transparent consensus summary rather than a combined physical score. `screening_rank` orders counties by this median (1 = most shape-burdened); tied median ranks share the minimum rank. Metric ranks use average ranks for ties. The CSV/GPKG also retain each component rank, raw score, rank range, population-standard-deviation of the four ranks (`metric_rank_sd`), and count of measures in the top 17 (top quartile) (`top_quartile_metric_count`).
- Boundary representation sensitivity is checked by recalculating perimeter compactness after topology-preserving simplification at 250 m and 1,000 m in EPSG:3086. These are diagnostic alternatives only; the published main metric ranks and consensus use the original input geometry. `perimeter_simplification_rank_range` is the rank span across original, 250 m, and 1,000 m variants.

## Stability and interpretation

The four metrics do **not** yield one uniformly stable county ordering. Pairwise Spearman rank correlations across the four rankings range from **{corr.to_numpy()[np.triu_indices(4,1)].min():.2f} to {corr.to_numpy()[np.triu_indices(4,1)].max():.2f}** (mean {np.mean(all_corr):.2f}). Perimeter compactness and convex-hull ratio align strongly (ρ = {corr.loc['rank_perimeter_compactness','rank_convex_hull_ratio']:.2f}), while elongation is weakly or negatively associated with the other dimensions (ρ range {min(corr.loc['rank_elongation_ratio', [x for x in rankcols if x!='rank_elongation_ratio']]):.2f} to {max(corr.loc['rank_elongation_ratio', [x for x in rankcols if x!='rank_elongation_ratio']]):.2f}). Across pairs of metrics, overlap of the top 17 counties is {min(q_inter)}–{max(q_inter)} counties. This indicates distinct geometric phenomena, not merely noise; the median rank is a convenient summary but can conceal disagreement.

Perimeter compactness is highly stable to the two tested generalizations: rank Spearman ρ is **{spearmanr(perim_base,perim250).statistic:.3f}** at 250 m and **{spearmanr(perim_base,perim1000).statistic:.3f}** at 1,000 m versus the original. The maximum individual rank shift is {int(max((perim_base-perim250).abs().max(),(perim_base-perim1000).abs().max()))} places. This is only a limited scale-sensitivity check; it does not test other source vintages, boundary digitization, alternate projections, or coastline/island inclusion rules.

The leading consensus counties are {', '.join(ranktop['county'].tolist()[:5])}. Their positions should be read alongside `metric_rank_range` and `top_quartile_metric_count`: wide rank ranges indicate metric-dependent classifications. For example, the overall ranking deliberately does not label a county “difficult” solely because it is large or geographically remote. At the low end, counties can simply have relatively compact shapes by these metrics, not necessarily easy service delivery.

## Output files

- `county_shape_sensitivity.csv`: one row per Florida county, ordered by consensus screening rank; raw metrics, component ranks, simplified-perimeter sensitivity, and consensus diagnostics.
- `screening.gpkg`: `florida_counties` layer, projected polygons with the same attributes for mapping and GIS review.
'''
with open(os.path.join(out,'assumptions.md'),'w') as f:f.write(md)
# Re-open and validate deliverables
check=pd.read_csv(csv_path)
gchk=gpd.read_file(gpkg_path,layer='florida_counties')
assert len(check)==67 and check.GEOID.nunique()==67
assert len(gchk)==67 and gchk.GEOID.nunique()==67 and gchk.crs.to_epsg()==3086 and gchk.geometry.is_valid.all()
print('created',[(x,os.path.getsize(os.path.join(out,x))) for x in ['county_shape_sensitivity.csv','screening.gpkg','assumptions.md']])
print('validated rows/crs',len(check),len(gchk),gchk.crs)
print(ranktop.to_string(index=False))
print('corr',round(min(all_corr),3),round(max(all_corr),3),'rankrange median',rank_range.median())