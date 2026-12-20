from scipy.stats import spearmanr, pearsonr
import numpy as np
# reconstruct in-memory from data? execute process fresh, do concise recompute table reads generated? no saved. 
# Execute straightforward recreate as previous
import geopandas as gpd,pandas as pd,os
base=os.environ['AGENT_DATA_DIR']
tr=gpd.read_file(os.path.join(base,'tracts_pa.gpkg'),layer='tracts',where="STATEFP = '42' AND COUNTYFP = '027'").to_crs('EPSG:26918')
rd=gpd.read_file(os.path.join(base,'roads_pa.gpkg'),layer='roads',where="county_geoid = '42027'").to_crs('EPSG:26918')
ac=pd.read_csv(os.path.join(base,'acs_pa.csv'),dtype={'GEOID':str});ac=ac[ac.GEOID.str.startswith('42027')]
sidx=rd.sindex; vals=[]
for _,r in tr.iterrows():
 ix=list(sidx.query(r.geometry,predicate='intersects'))
 vals.append((r.GEOID,r.ALAND/1e6,float(rd.geometry.iloc[ix].intersection(r.geometry).length.sum()/1000)))
x=pd.DataFrame(vals,columns=['GEOID','area','roadkm']).merge(ac[['GEOID','NAME','total_population_est']],on='GEOID')
x['popdens']=x.total_population_est/x.area;x['roaddens']=x.roadkm/x.area
print('counts correlations pop count/road length',spearmanr(x.total_population_est,x.roadkm),pearsonr(x.total_population_est,x.roadkm))
print('density logs Pearson',pearsonr(np.log10(x.popdens),np.log10(x.roaddens)))
print('area vs pop and road',spearmanr(x.area,x.total_population_est).statistic,spearmanr(x.area,x.roadkm).statistic)
print('quartile median',x.groupby(pd.qcut(x.roaddens,4,duplicates='drop')).agg(n=('GEOID','size'),road_density_med=('roaddens','median'),pop_density_med=('popdens','median')).to_string())
print('lowest and highest road density')
print(x.sort_values('roaddens')[['GEOID','NAME','roaddens','popdens','roadkm','area']].head(5).to_string(index=False))
print(x.sort_values('roaddens',ascending=False)[['GEOID','NAME','roaddens','popdens','roadkm','area']].head(5).to_string(index=False))