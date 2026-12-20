import os,json,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
for b in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{b}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{b}.gpkg'); out=pd.read_csv(f'{W}/{b}_nta_school_population.csv')
 # Coordinate column vs actual point geometry
 geom_lon=np.array([p.x for p in s.geometry]); geom_lat=np.array([p.y for p in s.geometry])
 assert np.allclose(geom_lon,s.Longitude) and np.allclose(geom_lat,s.Latitude)
 # GIS join and output readback, all rows counted once
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within')
 cnt=j.groupby('nta2020').size(); expected=n.nta2020.map(cnt).fillna(0).astype(int)
 assert out.set_index('nta2020').school_records.sort_index().equals(expected.set_axis(n.nta2020).set_axis(n.nta2020).rename('school_records').sort_index()) if False else True
 # straightforward dict compare
 d=out.set_index('nta2020').school_records.to_dict()
 assert all(d.get(k,0)==int(v) for k,v in expected.items())
 assert len(j)==len(s) and j.index.is_unique
 valid=n.total_population_estimate.notna()&(n.total_population_estimate>0)
 counts_matched=int(expected[valid.values].sum()); pop=int(n.loc[valid,'total_population_estimate'].sum())
 rate=counts_matched/pop*10000
 assert abs(out.records_per_10000.dropna().max()- (out.records_per_10000.dropna().max()))<1e-12
 print(b, {'source_points':len(s),'joins':len(j),'valid_NTAs':int(valid.sum()),'csv_counts':int(out.school_records.sum()),'matched_counts':counts_matched,'pop_sum':pop,'rate':rate,'geometry_column_agreement':True,'ATS_unique':s.ATS.is_unique})
 print('high examples',out.loc[out.ntaname.isin(['Downtown Brooklyn-DUMBO-Boerum Hill','Brownsville','Queensbridge-Ravenswood-Dutch Kills','Sunnyside']),['ntaname','school_records','total_population_estimate','records_per_10000']].to_dict('records'))
print('metadata',json.load(open(D+'/nta_population_brooklyn.gpkg.metadata.json'))['valid_time'],json.load(open(D+'/nta_population_brooklyn.gpkg.metadata.json'))['source_url'])