import geopandas as gpd,os,json
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']; fs={f.split('.')[0]:os.path.join(base,f) for f in os.listdir(base)}
fp=gpd.read_file(fs['ida_2021_lancaster_footprint']).to_crs(5070); sb=gpd.read_file(fs['ida_boundary_sensitivity']).to_crs(5070); tr=gpd.read_file(fs['lancaster_2020_population_tracts']).to_crs(5070)
A=unary_union(fp.geometry); B=unary_union(sb.geometry)
print('contains',B.covers(A),'area diff km2',(B.area-A.area)/1e6,'total percent',100*(B.area/A.area-1))
tr['landfrac']=tr['ALAND']/tr.geometry.area
# detail fractions among the tracts hit, projected geom area compared to Census land area
frac={}
for key,G in [('reconstructed',A),('sensitivity',B)]:
 ar=tr.geometry.intersection(G).area / tr.geometry.area
 frac[key]=ar
 print(key,[(tr.iloc[i]['GEOID'],round(float(tr.iloc[i]['landfrac']),4),round(float(ar.iloc[i]),4)) for i in range(len(tr)) if ar.iloc[i]>0])
# record update
p=os.path.join(ws,'skill_task_state.json'); state=json.load(open(p));
state['method']='Dissolved footprint geometries and reprojected all layers to EPSG:5070; estimated exposed population by summing 2020 tract total population times the fraction of each projected tract polygon overlapped by each flood polygon. Counted school points intersecting each boundary. Compared polygon area and containment.'
state['verified_evidence']=[{'input':'ida_2021_lancaster_footprint.gpkg','verified':'29 valid polygons, EPSG:4326; reconstructed footprint is fully covered by sensitivity boundary.'},{'input':'ida_boundary_sensitivity.gpkg','verified':'1 valid polygon, attribute buffered_sensitivity, EPSG:4326.'},{'input':'lancaster_2020_population_tracts.gpkg','verified':'116 valid tracts; population field P1_001N is 2020 population; source CRS EPSG:4269.'},{'input':'schools_lancaster_2021.gpkg','verified':'114 school points, school year 2020-2021, source CRS EPSG:4269.'}]
state['completed_operations']=['Reprojected to EPSG:5070 for area measurements and overlays.','Reconstructed footprint: area 0.79835 km²; sensitivity boundary: 1.19768 km²; sensitivity is 0.39933 km² (50.0%) larger and contains all reconstructed footprint area.','Estimated areal-weighted population: 864.3 vs 1,291.9; difference +427.7 people (+49.5%). Both intersect 5 tracts; 22,680 is the sum of whole populations in those tracts, not the exposed population estimate.','Zero of 114 supplied school points intersect either polygon.']
state['unresolved_assumptions']=['Uniform population distribution within each tract; exposure is an estimate, not observed impacts or count of people present during the 2021 flood.','2020 tract population is used as a proxy for the 2021 event-period population.','Polygon area weighting uses the full tract geometry (including any water); localized population distributions and building-level exposure are unavailable.','No damage, depth, duration, or vulnerability inference.']
state['next_action']='Report comparative estimates and explain sensitivity and limitations.'
json.dump(state,open(p,'w'),indent=2); print('updated',p)
