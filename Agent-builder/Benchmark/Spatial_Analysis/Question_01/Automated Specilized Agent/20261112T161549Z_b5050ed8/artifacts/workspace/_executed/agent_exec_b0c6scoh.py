import os,geopandas as gpd,pandas as pd,numpy as np
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')); fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg')).to_crs(2263)
pu=unary_union(fp.geometry.values); ntap=nta.to_crs(2263)
for m in [300,500]:
 buf=pu.buffer(m*3.280833333333333)
 ntap[f'within_{m}m_pct']=ntap.geometry.intersection(buf).area/ntap.geometry.area*100
csv=os.path.join(W,'brooklyn_park_property_screen.csv'); tab=pd.read_csv(csv)
tab=tab.merge(ntap[['nta2020','within_300m_pct','within_500m_pct']],on='nta2020',how='left',validate='one_to_one')
tab.to_csv(csv,index=False)
selected=['BK1401','BK1701','BK1202','BK1403','BK1101','BK1703','BK1201','BK1502','BK1704']
print(tab[tab.nta2020.isin(selected)][['nta2020','ntaname','within_300m_pct','within_400m_pct','within_500m_pct','within_800m_pct']].sort_values('nta2020').to_string(index=False,formatters={c:'{:.1f}%'.format for c in ['within_300m_pct','within_400m_pct','within_500m_pct','within_800m_pct']}))
print('median coverage all populated',tab[['within_300m_pct','within_400m_pct','within_500m_pct','within_800m_pct']].median().to_dict())