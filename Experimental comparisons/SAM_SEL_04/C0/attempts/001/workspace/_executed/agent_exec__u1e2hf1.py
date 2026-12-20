import geopandas as gpd, pandas as pd, os, shapely
D=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':'str'}); geo=gpd.read_file(D+'/tracts_pa.gpkg');
centre=geo[(geo.STATEFP.astype(str).str.zfill(2)=='42')&(geo.COUNTYFP.astype(str).str.zfill(3)=='027')].merge(acs,on='GEOID',suffixes=('_geo','_acs'),validate='one_to_one')
print(len(centre),centre.poverty_universe_est.isna().sum(), centre.geometry.is_valid.all(), shapely.__version__)
centre['rate']=centre.below_poverty_est/centre.poverty_universe_est
med=centre.rate.median(); print('median',med, 'rate minmax',centre.rate.min(),centre.rate.max(),'n qualifies',sum(centre.rate>=med));print(centre.loc[centre.rate>=med,['GEOID','NAME_acs','rate']].sort_values('GEOID').to_string(index=False))
