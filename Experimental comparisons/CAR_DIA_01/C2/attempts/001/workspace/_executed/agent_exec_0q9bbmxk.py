import pandas as pd, geopandas as gpd, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'hospitals.csv'); c=gpd.read_file(root/'counties.geojson')
tx=c[c.STATEFP.astype(str).str.zfill(2)=='48']
print('TX county count',len(tx),'names', sorted(tx.NAME.tolist()))
counties=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
print('target matches',tx[tx.NAME.isin(counties)][['GEOID','NAME']].sort_values('NAME').to_string(index=False))
x=d[(d.state=='TX') & (d.county.isin(counties))]
print('target rows',len(x),'counts county')
print(x.groupby('county').size().sort_values(ascending=False).to_string())
print('status',x.status.value_counts(dropna=False).to_dict())
print('types',x.type.value_counts(dropna=False).to_dict())
print('duplicates IDs', x.hospital_id.duplicated().sum(), 'coord duplicate rows',x.duplicated(['latitude','longitude']).sum(), 'unique coords',x[['latitude','longitude']].drop_duplicates().shape[0])
print('ranges',x.latitude.min(),x.latitude.max(),x.longitude.min(),x.longitude.max())
print('bad coords',x.latitude.isna().sum(),x.longitude.isna().sum(),(~x.latitude.between(-90,90)).sum(),(~x.longitude.between(-180,180)).sum())
print('source counts',x.source.value_counts().head(8).to_dict())
print('coord dup groups',x.groupby(['latitude','longitude']).size().sort_values(ascending=False).head(8).to_dict())
