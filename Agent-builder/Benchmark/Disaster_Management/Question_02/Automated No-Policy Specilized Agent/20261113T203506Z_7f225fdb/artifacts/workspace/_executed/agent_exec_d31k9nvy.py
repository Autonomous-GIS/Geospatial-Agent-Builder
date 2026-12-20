import geopandas as gpd, os
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; files={f.split('.')[0]:os.path.join(base,f) for f in os.listdir(base)}
fp=gpd.read_file(files['ida_2021_lancaster_footprint']).to_crs(5070); sens=gpd.read_file(files['ida_boundary_sensitivity']).to_crs(5070)
tracts=gpd.read_file(files['lancaster_2020_population_tracts']).to_crs(5070); sch=gpd.read_file(files['schools_lancaster_2021']).to_crs(5070)
G={'reconstructed':unary_union(fp.geometry),'sensitivity':unary_union(sens.geometry)}
tracts['pop_n']=tracts['P1_001N'].astype(int)
res={}
for k,g in G.items():
 inter=tracts.geometry.intersection(g)
 fractions=inter.area/tracts.geometry.area
 estimated=float((fractions*tracts['pop_n']).sum())
 hits=sch.geometry.intersects(g)
 sel=[]
 for ix,frac in fractions.items():
  if frac>0: sel.append((tracts.iloc[ix]['NAME_y'],int(tracts.iloc[ix]['pop_n']),float(frac),float(frac*tracts.iloc[ix]['pop_n'])))
 res[k]={'pop_est':estimated,'tracts_n':int((fractions>0).sum()),'whole_pop_intersecting_tracts':int(tracts.loc[fractions>0,'pop_n'].sum()),'schools_n':int(hits.sum()),'schools':sch.loc[hits,'NAME'].tolist(),'tracts':sel}
print({k:{kk:v for kk,v in r.items() if kk not in ('schools','tracts')} for k,r in res.items()})
print('tract detail',res)
print('pop diff',res['sensitivity']['pop_est']-res['reconstructed']['pop_est'],'pct over footprint',(res['sensitivity']['pop_est']/res['reconstructed']['pop_est']-1)*100)
