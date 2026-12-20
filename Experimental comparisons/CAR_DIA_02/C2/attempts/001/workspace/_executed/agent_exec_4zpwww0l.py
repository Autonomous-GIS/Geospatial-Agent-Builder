import geopandas as gpd,pandas as pd,numpy as np,pathlib,os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'"); r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy().to_crs(26912); r['geomkey']=r.geometry.normalize().to_wkb(hex=True); r['len_km']=r.length/1000
counts=r.geomkey.value_counts(); dupkeys=counts[counts>1].index
x=r[r.geomkey.isin(dupkeys)].copy()
print('duplicate groups',len(dupkeys),'records in groups',len(x),'extra record count',len(x)-len(dupkeys))
print('total dup group line len occurrences',x.len_km.sum(),'unique geom len',x.drop_duplicates('geomkey').len_km.sum(),'excess km',x.len_km.sum()-x.drop_duplicates('geomkey').len_km.sum())
print('duplicate count distribution',counts[counts>1].value_counts().sort_index().to_dict())
print('MTFCC distributions',x.MTFCC.value_counts().to_dict())
print('mixed type groups',sum(x.groupby('geomkey').MTFCC.nunique()>1))
print('examples')
for key,g in x.groupby('geomkey'):
 print(g[['LINEARID','MTFCC','len_km']].to_dict('records')); 
 if g.index[0] > 0 and key==list(x.groupby('geomkey').groups)[4]: break
print('excess by duplicate group quantiles',x.groupby('geomkey').len_km.first().describe(percentiles=[.5,.9,.99]).to_dict())