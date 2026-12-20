import os,json,geopandas as gpd,pandas as pd,numpy as np
from shapely.ops import unary_union
from scipy.stats import spearmanr,kendalltau
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
state=json.load(open(W+'/skill_task_state.json'))
table=pd.read_csv(W+'/brooklyn_park_proximity_rank_sensitivity.csv')
nta=gpd.read_file(D+'/park_property_area_nta.gpkg'); parks=gpd.read_file(D+'/park_property_footprints_nyc.gpkg')
bk=nta[nta.boroname.eq('Brooklyn')].copy().to_crs(2263); pp=parks.to_crs(2263); U=unary_union(pp.geometry.values)
print('CRS',bk.crs,'axis info',bk.crs.axis_info)
print('Rows',len(bk),len(pp),'Brooklyn park rows',sum(parks.borough=='B'),'valid',bk.geometry.is_valid.all(),pp.geometry.is_valid.all())
print('Source semantics',parks.park_data_semantics.dropna().unique().tolist(),'categories',parks.typecategory.value_counts().head(10).to_dict())
# CSV readback and recompute precise values
for nm, col, geom in [('centroid','centroid_dist_m','centroid'),('point_on_surface','point_on_surface_dist_m','representative_point')]:
 g=bk.geometry.centroid if geom=='centroid' else bk.geometry.representative_point()
 calc=np.array([z.distance(U)*.3048 for z in g])
 vals=table.set_index('nta2020')[col].reindex(bk.nta2020).to_numpy()
 print(nm,'max table-vs-recalc m',np.max(np.abs(calc-vals)),'zero count',np.sum(vals==0))
 # for zero points cover status
 zero=np.where(vals==0)[0]
 print(nm,'zero points covered union',sum(U.covers(g.iloc[i]) for i in zero),'boundary-only',sum(U.boundary.distance(g.iloc[i])<1e-8 for i in zero))
# independent nearest geometry distance for high impact and maximum-diff etc
for ntaname in ['Spring Creek-Starrett City','Jamaica Bay (West)','Flatlands','Fort Hamilton']:
 i=list(bk.ntaname).index(ntaname); row=bk.iloc[i]
 for kind,pt in [('centroid',row.geometry.centroid),('interior',row.geometry.representative_point())]:
  uni=pt.distance(U); direct=pp.geometry.distance(pt).min()
  nearidx=pp.geometry.distance(pt).idxmin(); feat=pp.loc[nearidx]
  print(ntaname,kind,'union/direct ft',uni,direct,'delta',abs(uni-direct),'nearest',feat.name311,'type',feat.typecategory)
# verify ranks and summary
for x,y in [('centroid_dist_m','centroid_rank'),('point_on_surface_dist_m','point_on_surface_rank')]:
 computed=table[x].rank(method='average').to_numpy()
 print(y,'rank readback max abs error',np.max(np.abs(computed-table[y].to_numpy())))
print('state artifact refs',state.get('evidence',{}).get('csv_artifact'),state.get('evidence',{}).get('Spearman_rank_correlation'))
print('table cols',table.columns.tolist())
