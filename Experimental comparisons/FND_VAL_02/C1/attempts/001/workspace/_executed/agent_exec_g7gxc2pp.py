import geopandas as gpd, pandas as pd, numpy as np, os
base=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(base,'roads_wa.gpkg'),layer='roads').reset_index(drop=True); counties=gpd.read_file(os.path.join(base,'counties.geojson'))
roads['_audit_row']=np.arange(len(roads)); wa=counties[counties.STATEFP=='53'][['GEOID','NAME','geometry']].reset_index(drop=True)
rp=roads.to_crs('EPSG:5070'); cp=wa.to_crs('EPSG:5070')
cand=gpd.sjoin(rp[['_audit_row','geometry']],cp,how='inner',predicate='intersects')
li=cand.index.to_numpy(); ri=cand['index_right'].to_numpy(dtype=int)
ints=rp.geometry.iloc[li].reset_index(drop=True).intersection(cp.geometry.iloc[ri].reset_index(drop=True))
cand['overlap_m']=ints.length.to_numpy()
pos=cand[cand.overlap_m>0.001]
agg=pos.groupby(['_audit_row','GEOID'],as_index=False).overlap_m.sum().rename(columns={'_audit_row':'row'})
length=pd.Series(rp.geometry.length.to_numpy(),index=range(len(roads)))
rec=agg.merge(roads[['county_geoid']].rename_axis('row').reset_index(),on='row',how='left'); rec=rec[rec.GEOID==rec.county_geoid]
rec_sum=rec.groupby('row').overlap_m.sum(); dom=agg.sort_values(['row','overlap_m','GEOID'],ascending=[True,False,True]).drop_duplicates('row').set_index('row'); sumover=agg.groupby('row').overlap_m.sum()
share=rec_sum/length; sharesum=sumover/length
status=pd.Series('NO_INTERSECTION',index=range(len(roads))); status.loc[share.index[share>=.99]]='STRONG_MATCH'; status.loc[share.index[(share>=.5)&(share<.99)]]='PARTIAL_MATCH'; status.loc[share.index[share<.5]]='ASSOCIATION_MISMATCH'
print('length zero',int((length<=.001).sum()),'no pos int',len(set(range(len(roads)))-set(agg.row)))
print('overlap sum',sharesum.describe(percentiles=[.5,.9,.99]).to_dict(),'greater1',int((sharesum>1.0001).sum()))
print('statuses',status.value_counts().to_dict())
king=roads.county_geoid.eq('53033'); print('King statuses',status[king].value_counts().to_dict(),'n',king.sum()); print('King share',share[king].describe(percentiles=[.5,.9,.99]).to_dict())
bad=np.where(status.eq('ASSOCIATION_MISMATCH'))[0]
print('bad sample',[(i,roads.loc[i,'LINEARID'],roads.loc[i,'county_geoid'],dom.loc[i,'GEOID'] if i in dom.index else None,round(float(share.get(i,0)),3)) for i in bad[:10]])
print('King bad count',int(((status=='ASSOCIATION_MISMATCH')&king).sum()))