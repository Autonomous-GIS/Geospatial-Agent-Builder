import os,csv,json,hashlib
from PIL import Image
W=os.environ['AGENT_WORKSPACE']
files=['map.png','map_data.csv','decision_note.md','analysis.py']
for f in files:
 p=os.path.join(W,f); print(f,os.path.getsize(p),hashlib.sha256(open(p,'rb').read()).hexdigest()[:16])
im=Image.open(os.path.join(W,'map.png')); print('png',im.size,im.mode)
with open(os.path.join(W,'map_data.csv')) as f: rows=list(csv.DictReader(f))
print('csv rows',len(rows),'count',rows[0]['valid_cell_count'],'coverage centers %',rows[0]['valid_pct_rasterized_inside'],'area ratio pct approx',rows[0]['valid_area_to_county_area_ratio_pct_approx'])
note=open(os.path.join(W,'decision_note.md')).read(); print('note_words',len(note.split()))
sp=os.path.join(W,'skill_task_state.json'); st=json.load(open(sp)); st['completed_operations']=['inspected source metadata, mask and county feature','computed native-grid masked summary statistics and pixel-area coverage approximation','generated projected display map with bilinear resampling only for display','visually inspected map rendering and corrected context extent/warp nodata issue','reran analysis.py; passed count, finite values, quantile-order and artifact-size assertions','validated CSV fields, PNG dimensions and decision note word limit']
st['verified_evidence']['computed_results']={'valid_native_cells':4004334,'rasterized_county_cell_centers':4004334,'valid_fraction_of_rasterized_centers_pct':100.0,'county_area_geodesic_km2':2890.1443313,'summed_valid_cell_area_km2_approx':2890.2872499,'value_stats_source_units_undocumented':{'min':176.7043152,'p05':276.4543854,'median':440.5271912,'mean':451.9482185,'p95':651.0242300,'max':801.1984863}}
st['verified_evidence']['artifacts']={f:os.path.join(W,f) for f in files}
st['validation_gates'].update({'display':'rendered and visually inspected; county clip and local UTM extent valid; display bilinear only','descriptive_statistics':'native-grid mask used; all center-in-county cells finite and valid; numeric assertions passed','coverage_area':'pixel-area sum approximate; slight excess vs geodesic polygon area due boundary pixelization','absolute_accuracy':'not assessed; no independent checkpoints and vertical metadata unavailable'})
st['next_action']='Deliver artifacts and state limits clearly.'
json.dump(st,open(sp,'w'),indent=2)
