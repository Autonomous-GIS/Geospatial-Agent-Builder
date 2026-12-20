import geopandas as gpd, os, pandas as pd
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(D,'school_summary_b.gpkg')); n=gpd.read_file(os.path.join(D,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(D,'schools_brooklyn.gpkg'))
for pred in ['within','intersects']:
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate=pred)
 cnt=j.groupby('nta2020').size().rename('calc').reset_index()
 z=n[['nta2020','ntaname']].merge(cnt,on='nta2020',how='left').fillna({'calc':0}).merge(a[['nta2020','school_count']],on='nta2020').merge(b[['nta2020','school_count']],on='nta2020',suffixes=('_a','_b'))
 print(pred, z.columns.tolist(), 'sum',z.calc.sum(),'equal A', (z.calc==z.school_count_a).all(),'equal B',(z.calc==z.school_count_b).all(), 'deltas calc-A', (z.calc-z.school_count_a).describe().to_dict())
 print('diff from A rows',z.loc[z.calc!=z.school_count_a,['nta2020','ntaname','calc','school_count_a','school_count_b']].to_string(index=False))
# Which differing summary rows no assigned data etc
j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within')
print('unmatched',j.nta2020.isna().sum())
# geometric exact identity and valid
print('boundaries valid',n.geometry.is_valid.all(),'empties',n.geometry.is_empty.sum(),'unique keys',n.nta2020.nunique())
print('same geometry set A-N by key',a.set_index('nta2020').geometry.sort_index().equals(n.set_index('nta2020').geometry.sort_index()))