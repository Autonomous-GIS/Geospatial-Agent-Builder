import os,pandas as pd,sqlite3, json
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'acs_fl.csv'))
print(df.shape,df.dtypes.to_dict()); print('state counts',df.state.value_counts().head()); print('unique counties',df[['state','county']].drop_duplicates().shape)
print('missing',df.isna().sum().to_dict())
print('county codes',sorted(df.county.unique())[:], 'GEOID dtype',df.GEOID.dtype)
print('bounds estimates',df[['total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']].describe().to_string())
print('negative', (df.select_dtypes('number')<0).sum().to_dict()); print('poverty invalid', ((df.below_poverty_est>df.poverty_universe_est)|(df.poverty_universe_est>df.total_population_est)).sum())
gp=os.path.join(D,'tracts_fl.gpkg'); con=sqlite3.connect(gp); print('tables',con.execute("select name from sqlite_master where type='table'").fetchall()); print('contents',con.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall()); print('spatial ref',con.execute('select srs_name,srs_id from gpkg_spatial_ref_sys where srs_id in (4326,4269)').fetchall())
