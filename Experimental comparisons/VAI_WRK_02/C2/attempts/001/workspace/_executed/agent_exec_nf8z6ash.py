import os,pathlib,json,math,collections
import rasterio,numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
required=['coconino_joint_coverage.json','joint_coverage.tif','fitness_for_use.md']
print('required files:',{n:(ws/n).is_file() for n in required})
j=json.loads((ws/required[0]).read_text()); md=(ws/required[2]).read_text()
with rasterio.open(ws/'joint_coverage.tif') as s:
 hist=collections.Counter();
 for _,win in s.block_windows(1):
  a=s.read(1,window=win); k,v=np.unique(a,return_counts=True); hist.update(dict(zip(k.tolist(),v.tolist())))
 gridprod=s.width*s.height
 meta={'crs':s.crs.to_string(),'shape':[s.height,s.width],'transform':list(s.transform),'dtype':s.dtypes[0],'nodata':s.nodata,'description':s.descriptions[0]}
print('actual raster histogram',dict(sorted(hist.items())),'total',sum(hist.values()),'grid',gridprod,'meta',meta)
res=j['results']; den=res['denominator']['aoi_center_cells']; joint=res['valid_data_coverage']['joint']['valid_cells']; invalid=res['valid_data_coverage']['joint']['invalid_either_cells'];
print('JSON reconciliation',den,joint,invalid,joint+invalid,'percent',joint/den*100,'area',joint*900/1e6)
print('JSON vs TIFF',hist.get(1),hist.get(0),hist.get(255),hist.get(1)==joint,hist.get(0)==invalid,sum(hist.values())==gridprod)
print('report states key findings', all(s in md for s in ['99.9856%','53,678,910','7,755','48,311.019 km²','NoData']))
print('source files',[(p.name,p.stat().st_size) for p in data.iterdir() if p.is_file()])
