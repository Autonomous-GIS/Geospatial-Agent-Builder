import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'H02_regional.gpkg'))
h=g[g.huc12.notna()].copy(); h['huc12']=h.huc12.astype(str); h['tohuc']=h.tohuc.astype('string')
target='020503061107'; upstream={target}; changed=True
while changed:
 old=len(upstream)
 upstream |= set(h.loc[h.tohuc.isin(upstream),'huc12'])
 changed=len(upstream)>old
sub=h[h.huc12.isin(upstream)].sort_values('huc12')
print('N',len(sub),'area sum km2',sub.areasqkm.sum())
print(sub[['huc12','name','areasqkm','tohuc']].to_string(index=False))
print('incomplete targets (tohuc absent)', sorted(set(sub.tohuc.dropna())-set(h.huc12)))
# all units lacking downstream ID
print('null tohuc upstream candidates',h[h.tohuc.isna()][['huc12','name']].to_string(index=False))
