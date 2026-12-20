import os,pathlib,pandas as pd, numpy as np,json,ast
from PIL import Image
from shapely.geometry import shape,Point
import geopandas as gpd
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
src=pd.read_csv(base/'hospitals.csv'); out=pd.read_csv(ws/'map_data.csv')
expected=src[(src.state=='AZ')&(src.county=='Pima')&(src.status=='OPEN')].copy()
assert set(expected.hospital_id)==set(out.hospital_id) and len(expected)==len(out)==21
assert out.hospital_id.nunique()==len(out)
joined=expected[['hospital_id','beds','latitude','longitude','status']].merge(out[['hospital_id','beds','latitude','longitude','status','capacity_status']],on='hospital_id',suffixes=('_src','_out'),validate='one_to_one')
assert joined.beds_src.fillna(-999).equals(joined.beds_out.fillna(-999))
assert np.allclose(joined[['latitude_src','longitude_src']].values,joined[['latitude_out','longitude_out']].values)
assert out.capacity_status.value_counts().to_dict()=={'known_positive':16,'unknown':5}
assert not out.beds.eq(0).any()
g=json.load(open(base/'counties.geojson')); f=[x for x in g['features'] if x['properties'].get('GEOID')=='04019'][0]
poly=shape(f['geometry']); outside=[]
for r in out.itertuples():
 if not poly.intersects(Point(r.longitude,r.latitude)): outside.append(r.hospital_id)
assert len(outside)==1
print({'source_rows':len(src),'selected_rows':len(expected),'csv_fields':out.columns.tolist(),'known_bed_range':[out.beds.min(),out.beds.max()], 'zero_rows':int(out.beds.eq(0).sum()),'null_rows':int(out.beds.isna().sum()),'outside_boundary_ids':outside,'png_mode_size':(Image.open(ws/'map.png').mode,Image.open(ws/'map.png').size),'artifacts_exist':all((ws/n).is_file() for n in ['map.png','map_data.csv','decision_note.md','analysis.py'])})
# formula and legend values as encoded by script
factor=720/541; areas={v:factor*v for v in [1,4,50,250,541]}
print({'area_test_ratio_4_to_1':areas[4]/areas[1],'area_monotonic':all(areas[a]<areas[b] for a,b in zip([1,4,50,250],[4,50,250,541])),'max_area':areas[541]})
