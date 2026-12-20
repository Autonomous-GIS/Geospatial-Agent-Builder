import geopandas as gpd, pandas as pd, numpy as np, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
roads=gpd.read_file(base/'roads_wa.gpkg',layer='roads').reset_index(drop=True)
counties=gpd.read_file(base/'counties.geojson')
assert roads.crs and counties.crs and roads.crs==counties.crs
roads['_source_row']=np.arange(len(roads),dtype=int)
wa=counties.loc[counties['STATEFP'].astype(str).str.zfill(2)=='53',['GEOID','NAME','geometry']].copy().reset_index(drop=True)
assert wa['GEOID'].is_unique
# Transform to projected metres before measuring; EPSG:32610 is the UTM zone for King County and western Washington.
crs_measure='EPSG:32610'; rp=roads.to_crs(crs_measure); cp=wa.to_crs(crs_measure)
# County candidate pairs. Intersections that only touch at a point contribute zero linear length.
pairs=gpd.sjoin(rp[['_source_row','geometry']],cp,how='inner',predicate='intersects')
li=pairs.index.to_numpy(); ri=pairs['index_right'].to_numpy(dtype=int)
intersections=rp.geometry.iloc[li].reset_index(drop=True).intersection(cp.geometry.iloc[ri].reset_index(drop=True))
pairs['overlap_m']=intersections.length.to_numpy()
pos=pairs.loc[pairs['overlap_m']>0.001,[' _source_row' if False else '_source_row','GEOID','overlap_m']].copy()
by_county=pos.groupby(['_source_row','GEOID'],as_index=False)['overlap_m'].sum()
# Source lengths and county recorded-name lookup
line_len=pd.Series(rp.geometry.length.to_numpy(),index=np.arange(len(roads)))
county_lookup=wa.set_index('GEOID')['NAME'].to_dict()
recorded=roads['county_geoid'].astype('string')
valid_code=recorded.isin(county_lookup)
recorded_overlap=by_county.merge(pd.DataFrame({'_source_row':np.arange(len(roads)), 'county_geoid':recorded}),on='_source_row',how='left')
recorded_overlap=recorded_overlap.loc[recorded_overlap['GEOID'].astype('string')==recorded_overlap['county_geoid']]
rec_len=recorded_overlap.groupby('_source_row')['overlap_m'].sum()
all_len=by_county.groupby('_source_row')['overlap_m'].sum()
# Dominant county by positive linear overlap; deterministic tie-break on GEOID.
dominant=(by_county.sort_values(['_source_row','overlap_m','GEOID'],ascending=[True,False,True]).drop_duplicates('_source_row').set_index('_source_row'))
# Counties touched by positive length, sorted codes
mapped_codes=by_county.sort_values(['_source_row','GEOID']).groupby('_source_row')['GEOID'].agg(lambda x:'|'.join(map(str,x)))
rec_m=rec_len.reindex(range(len(roads)),fill_value=0.0); mapped_m=all_len.reindex(range(len(roads)),fill_value=0.0)
rec_pct=rec_m/line_len.replace(0,np.nan)*100
coverage_pct=mapped_m/line_len.replace(0,np.nan)*100
dom_geo=dominant['GEOID'].reindex(range(len(roads)))
dom_name=dom_geo.map(county_lookup)
dom_pct=dominant['overlap_m'].reindex(range(len(roads)))/line_len*100
status=np.full(len(roads),'NO_INTERSECTION',dtype=object)
has=coverage_pct.fillna(0)>0
status[has & (rec_pct.fillna(0)>=99)]='STRONG_MATCH'
status[has & (rec_pct.fillna(0)>=50) & (rec_pct.fillna(0)<99)]='PARTIAL_MATCH'
status[has & (rec_pct.fillna(0)<50)]='ASSOCIATION_MISMATCH'
status[~valid_code.to_numpy()]='INVALID_RECORDED_GEOID'
# Compose report with all source attribute records plus metrics, one per source feature.
result=roads.drop(columns='geometry').rename(columns={'_source_row':'source_row'}).copy()
result['recorded_county_name']=recorded.map(county_lookup)
result['line_length_m']=line_len.to_numpy()
result['recorded_county_overlap_m']=rec_m.to_numpy()
result['recorded_county_length_pct']=rec_pct.to_numpy()
result['dominant_mapped_geoid']=dom_geo.to_numpy()
result['dominant_mapped_county']=dom_name.to_numpy()
result['dominant_mapped_length_pct']=dom_pct.to_numpy()
result['mapped_county_geoids']=mapped_codes.reindex(range(len(roads))).fillna('').to_numpy()
result['county_coverage_length_pct']=coverage_pct.to_numpy()
result['audit_status']=status
csv_path=out/'road_boundary_audit.csv'; result.to_csv(csv_path,index=False)
# Additional King-oriented summary including roads recorded outside King that have positive-length mapped overlap in King.
king_mask=recorded.eq('53033').to_numpy()
king_counts=pd.Series(status[king_mask]).value_counts().to_dict()
king_in_other=by_county[(by_county.GEOID=='53033') & (by_county._source_row.map(lambda i: recorded.iloc[int(i)]!='53033'))]
print('rows',len(result),'columns',len(result.columns),'statuses',pd.Series(status).value_counts().to_dict())
print('King recorded',int(king_mask.sum()),'King statuses',king_counts,'King median rec pct',float(rec_pct[king_mask].median()),'King mean rec pct',float(rec_pct[king_mask].mean()),'King mapped-from-other records',int(king_in_other._source_row.nunique()))
print('county codes valid',bool(valid_code.all()),'invalid geom roads',int((~roads.geometry.is_valid).sum()),'missing geom',int(roads.geometry.isna().sum()),'empty',int(roads.geometry.is_empty.sum()))
print('coverage min/max',float(coverage_pct.min()),float(coverage_pct.max()),'uncovered records',int((coverage_pct.fillna(0)==0).sum()),'over 100 pct',int((coverage_pct>100.00001).sum()))
print('csv bytes',csv_path.stat().st_size,'head fields',result.columns.tolist())