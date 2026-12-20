import geopandas as gpd, pandas as pd, numpy as np, shapely, os, math
from scipy.stats import spearmanr
src=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
out=os.environ['AGENT_WORKSPACE']
os.makedirs(out,exist_ok=True)
g=gpd.read_file(src)
fl=g[g['STATEFP'].astype(str)=='12'].copy().to_crs('EPSG:3086').reset_index(drop=True)
assert len(fl)==67 and fl['GEOID'].nunique()==67

def geom_metrics(geom):
    a=geom.area; p=geom.length
    hull=geom.convex_hull
    rect=geom.minimum_rotated_rectangle
    coords=list(rect.exterior.coords)
    lens=[math.hypot(coords[i+1][0]-coords[i][0],coords[i+1][1]-coords[i][1]) for i in range(4)]
    lens=sorted(lens,reverse=True)
    circle=shapely.minimum_bounding_circle(geom)
    return {'area_km2':a/1e6, 'perimeter_km':p/1000,
      'perimeter_compactness':p*p/(4*math.pi*a),
      'convex_hull_ratio':hull.area/a,
      'elongation_ratio': lens[0]/lens[1] if lens[1] else np.nan,
      'inverse_reock':circle.area/a}
metrics=pd.DataFrame([geom_metrics(x) for x in fl.geometry])
df=pd.concat([fl[['GEOID','NAME','COUNTYFP','CENSUSAREA']].reset_index(drop=True),metrics],axis=1)
score_cols=['perimeter_compactness','convex_hull_ratio','elongation_ratio','inverse_reock']
rank_cols=[]
for c in score_cols:
    rc='rank_'+c
    df[rc]=df[c].rank(method='average',ascending=False)
    rank_cols.append(rc)
# Boundary representation sensitivity: simplify on projected geometry, preserving topology
for tolerance,label in [(250,'250m'),(1000,'1000m')]:
    vals=[geom_metrics(x.simplify(tolerance,preserve_topology=True))['perimeter_compactness'] for x in fl.geometry]
    sc=f'perimeter_compactness_{label}'
    df[sc]=vals
    rc=f'rank_perimeter_{label}'
    df[rc]=df[sc].rank(method='average',ascending=False)
    rank_cols.append(rc)
df['median_metric_rank']=df[[f'rank_{c}' for c in score_cols]].median(axis=1)
df['mean_metric_rank']=df[[f'rank_{c}' for c in score_cols]].mean(axis=1)
df['metric_rank_sd']=df[[f'rank_{c}' for c in score_cols]].std(axis=1,ddof=0)
df['metric_rank_min']=df[[f'rank_{c}' for c in score_cols]].min(axis=1)
df['metric_rank_max']=df[[f'rank_{c}' for c in score_cols]].max(axis=1)
df['metric_rank_range']=df.metric_rank_max-df.metric_rank_min
df['top_quartile_metric_count']=(df[[f'rank_{c}' for c in score_cols]]<=17).sum(axis=1)
df['screening_rank']=df.median_metric_rank.rank(method='min',ascending=True).astype(int)
df['perimeter_simplification_rank_range']=df[['rank_perimeter_250m','rank_perimeter_1000m','rank_perimeter_compactness']].max(axis=1)-df[['rank_perimeter_250m','rank_perimeter_1000m','rank_perimeter_compactness']].min(axis=1)
# metrics
corr=pd.DataFrame(index=score_cols,columns=score_cols,dtype=float)
for a in score_cols:
 for b in score_cols:corr.loc[a,b]=spearmanr(df[a],df[b]).statistic
print('correlations\n',corr.round(2).to_string())
print('Top composite')
print(df.sort_values(['screening_rank','NAME'])[['NAME','screening_rank','median_metric_rank','metric_rank_range','top_quartile_metric_count']].head(15).to_string(index=False))
print('low composite')
print(df.sort_values('screening_rank').tail(10)[['NAME','screening_rank','median_metric_rank']].to_string(index=False))
print('perimeter rank stability correlations')
for r in ['rank_perimeter_250m','rank_perimeter_1000m']:
 print(r,spearmanr(df['rank_perimeter_compactness'],df[r]).statistic,'max rank swing',df[r].sub(df['rank_perimeter_compactness']).abs().max())
print('Metric rank ranges summary',df.metric_rank_range.describe().to_dict())
print('Top quartile intersection counts')
for c in score_cols:
 print(c,df.loc[df[f'rank_{c}']<=17,'NAME'].tolist())