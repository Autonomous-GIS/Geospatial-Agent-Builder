import geopandas as gpd, os, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(D,'school_summary_b.gpkg')); n=gpd.read_file(os.path.join(D,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(D,'schools_brooklyn.gpkg'))
# point assignment within polygons, all predicate relationships
for pred in ['within','intersects']:
 try:
  j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate=pred)
  print(pred,'joined rows',len(j),'assigned rows',j.nta2020.notna().sum(),'unique schools assigned',j.index[j.nta2020.notna()].nunique(),'multi-match school rows',int(j.index[j.nta2020.notna()].value_counts().gt(1).sum()))
  counts=j.groupby('nta2020').size().rename('cnt').reset_index()
  z=n[['nta2020','ntaname']].merge(counts,on='nta2020',how='left').fillna({'cnt':0}).merge(a[['nta2020','school_count']],on='nta2020').merge(b[['nta2020','school_count']],on='nta2020')
  print('count compare A equal', (z.cnt==z.school_count).all(),'B equal',(z.cnt==z.school_count_y).all(),'calc total',z.cnt.sum())
  print('under A',int((z.cnt<z.school_count).sum()),'over A',int((z.cnt>z.school_count).sum()),'first records',z.loc[z.cnt!=z.school_count].head(6).to_dict('records'))
 except Exception as e: print(pred,'ERROR',repr(e))
print('ATS duplicates',s.ATS.duplicated().sum(),'null',s.ATS.isna().sum(),'geometry empty',s.geometry.is_empty.sum())
print('coord discrepancies',np.max(np.abs(s.geometry.x-s.Longitude)),np.max(np.abs(s.geometry.y-s.Latitude)))
print('summary differences distribution', (b.school_count-a.school_count).value_counts().to_dict(), 'equal rows',int((b.school_count==a.school_count).sum()))
