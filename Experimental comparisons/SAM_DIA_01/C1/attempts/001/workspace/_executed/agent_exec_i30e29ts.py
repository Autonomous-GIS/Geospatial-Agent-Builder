# check coverage gaps and overcount from current locals
sums=intersections.groupby('road_i').overlap_m.sum()
per=sums.reindex(range(len(roads)),fill_value=0)
print('no overlap',int((per==0).sum()),'length km',roads.loc[per==0,'len_m'].sum()/1000)
print('overlap excess roads',int((per>roads.len_m+0.01).sum()),'excess km',(per-roads.len_m).clip(lower=0).sum()/1000)
print('under roads',int((per<roads.len_m-0.01).sum()),'under km',(roads.len_m-per).clip(lower=0).sum()/1000)
print('tract county coverage areas difference', float(shapely.union_all(tract_geoms).symmetric_difference(county).area/1e6))
