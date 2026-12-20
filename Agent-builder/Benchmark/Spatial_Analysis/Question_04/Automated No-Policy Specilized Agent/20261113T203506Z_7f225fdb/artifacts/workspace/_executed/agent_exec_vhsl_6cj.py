import geopandas as gpd,os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; n=gpd.read_file(os.path.join(D,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(D,'schools_brooklyn.gpkg')); a=gpd.read_file(os.path.join(D,'school_summary_a.gpkg'));b=gpd.read_file(os.path.join(D,'school_summary_b.gpkg'))
j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within'); c=j.groupby('nta2020').size().rename('recount').reset_index()
z=n[['nta2020','ntaname']].merge(c,on='nta2020',how='left').merge(a[['nta2020','school_count']].rename(columns={'school_count':'A'}),on='nta2020').merge(b[['nta2020','school_count']].rename(columns={'school_count':'B'}),on='nta2020')
print('NaNs',z.isna().sum().to_dict(),'rows',len(z))
print(z.loc[z.recount!=z.A].head(10).to_string(index=False))
print('unique recount totals',z.recount.sum(),'A',z.A.sum(),'diff count', (z.recount-z.A).value_counts().to_dict())
