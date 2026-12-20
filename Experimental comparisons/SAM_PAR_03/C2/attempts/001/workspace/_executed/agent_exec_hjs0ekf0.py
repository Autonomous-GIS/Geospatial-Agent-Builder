import pandas as pd, geopandas as gpd, numpy as np, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(base/'tracts_az.gpkg',layer='tracts'); h=pd.read_csv(base/'hospitals.csv')
pinal=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')].copy()
print('pinal tracts',len(pinal),'unique GEOID',pinal.GEOID.nunique(),'tract geometry validity',pinal.geometry.is_valid.sum(),'empty',pinal.geometry.is_empty.sum())
print('hospital statuses',h.status.value_counts(dropna=False).to_dict(),'open rows',sum(h.status=='OPEN'),'open unique IDs',h.loc[h.status=='OPEN','hospital_id'].nunique())
print('duplicate hospital ids',h.hospital_id.duplicated().sum(),'open duplicate IDs',h.loc[h.status=='OPEN','hospital_id'].duplicated().sum())
print('missing hospital coords',h[['latitude','longitude']].isna().any(axis=1).sum(),'bad coordinates',(~h.latitude.between(-90,90)|~h.longitude.between(-180,180)).sum())
print('hosp county Pinal open',len(h[(h.status=='OPEN')&(h.county_fips==4021)]))
print('intpt numeric errors',pinal.INTPTLAT.str.extract(r'([+-]?\d+(?:\.\d+)?)',expand=False).isna().sum())
print('pinal county bounds',pinal.total_bounds)
# construct internal points and count using projected points
from shapely.geometry import Point
pinal['geometry']=gpd.points_from_xy(pd.to_numeric(pinal.INTPTLON),pd.to_numeric(pinal.INTPTLAT),crs='EPSG:4326')
opens=h[(h.status=='OPEN')].drop_duplicates('hospital_id').copy()
opens=opens[opens.latitude.notna()&opens.longitude.notna()]
hg=gpd.GeoDataFrame(opens,geometry=gpd.points_from_xy(opens.longitude,opens.latitude),crs='EPSG:4326')
pm=pinal.to_crs('EPSG:26912'); hm=hg.to_crs('EPSG:26912')
# distance matrix via shapely
D=np.array([[a.distance(b) for b in hm.geometry] for a in pm.geometry])
c5=(D<=5000).sum(axis=1); c10=(D<=10000).sum(axis=1)
print('counts 5km summary',pd.Series(c5).describe().to_dict())
print('counts 10km summary',pd.Series(c10).describe().to_dict())
print('zero5',int((c5==0).sum()),'positive10amongzero5',int(((c5==0)&(c10>0)).sum()),'any increments',int((c10>c5).sum()),'total count sums',int(c5.sum()),int(c10.sum()))
print('tract zero5 => positive10',pinal.loc[(c5==0)&(c10>0),['GEOID','NAMELSAD']].assign(c5=c5[(c5==0)&(c10>0)],c10=c10[(c5==0)&(c10>0)]).to_string(index=False))
