import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']; npath=os.path.join(W,'review_notes.md')
text=open(npath,encoding='utf-8').read().replace('The output includes 35 genuinely multipart clipped line features.','The output includes 34 genuinely multipart clipped line features (the other features are stored as one-part MultiLineStrings).')
open(npath,'w',encoding='utf-8').write(text)
ap=os.path.join(W,'road_attribute_audit.csv'); a=pd.read_csv(ap)
row={'section':'geometry','metric':'total_clipped_length_m','field':'length_m','value':'sum','count':float(pd.read_csv(ap).query("section == 'geometry' and metric == 'length_m_quantile' and value == '1.0'").count.iloc[0]) if False else '', 'denominator':len(__import__('geopandas').read_file(os.path.join(W,'king_roads_reviewed.gpkg'),layer='king_roads_reviewed')),'percent':'','assessment':'descriptive','notes':'Total of clipped feature lengths in EPSG:26910 metres.'}
import geopandas as gpd
z=gpd.read_file(os.path.join(W,'king_roads_reviewed.gpkg'),layer='king_roads_reviewed')
row['count']=float(z.length_m.sum()); a=pd.concat([a,pd.DataFrame([row])],ignore_index=True); a.to_csv(ap,index=False)
print('notes updated, total',row['count'],'multipart',sum(len(g.geoms)>1 for g in z.geometry))