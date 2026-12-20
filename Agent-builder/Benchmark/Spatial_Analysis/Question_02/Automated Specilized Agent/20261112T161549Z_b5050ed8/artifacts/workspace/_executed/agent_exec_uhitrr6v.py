import geopandas as gpd,os,numpy as np,pandas as pd
from scipy.stats import spearmanr,kendalltau
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
bk=gpd.read_file(D+'/park_property_area_nta.gpkg'); bk=bk[bk.boroname.eq('Brooklyn')].to_crs(2263)
pa=gpd.read_file(D+'/park_property_footprints_nyc.gpkg').to_crs(2263)
from shapely.ops import unary_union
u=unary_union(pa.geometry.values)
cd=bk.geometry.centroid.map(lambda p:p.distance(u)).to_numpy()
rd=bk.geometry.representative_point().map(lambda p:p.distance(u)).to_numpy()
bk['c_m']=cd*.3048; bk['r_m']=rd*.3048
bk['crank']=pd.Series(bk.c_m).rank(method='average',ascending=True).values
bk['rrank']=pd.Series(bk.r_m).rank(method='average',ascending=True).values
print('spearman distances',spearmanr(bk.c_m,bk.r_m).statistic,'kendall',kendalltau(bk.c_m,bk.r_m).statistic)
print('zero counts',int((bk.c_m==0).sum()),int((bk.r_m==0).sum()))
diff=(bk.rrank-bk.crank).abs()
print('rank diff avg ties median mean max <=5 <=10',diff.median(),diff.mean(),diff.max(),int((diff<=5).sum()),int((diff<=10).sum()))
print('quartile same',sum(((bk.crank-1)//(69/4))==((bk.rrank-1)//(69/4))))
print('largest movement')
print(bk.assign(drank=bk.rrank-bk.crank,adr=diff).sort_values('adr',ascending=False)[['ntaname','c_m','r_m','crank','rrank','drank','adr']].head(12).to_string(index=False))
print('stable ends')
print('rep nearest',bk.sort_values(['r_m','ntaname'])[['ntaname','r_m','rrank','c_m','crank']].head(15).to_string(index=False))
print('rep farthest',bk.sort_values(['r_m','ntaname'],ascending=[False,True])[['ntaname','r_m','rrank','c_m','crank']].head(10).to_string(index=False))
# number of top quartile common and bottom, threshold rank 17.25 etc
q=69/4
c_top=set(bk.loc[bk.crank<=q,'nta2020']);r_top=set(bk.loc[bk.rrank<=q,'nta2020'])
c_bottom=set(bk.loc[bk.crank>3*q,'nta2020']); r_bottom=set(bk.loc[bk.rrank>3*q,'nta2020'])
print('top quartile common/intersection/union',len(c_top&r_top),len(c_top),len(r_top),'bottom',len(c_bottom&r_bottom),len(c_bottom),len(r_bottom))
print('rank differences abs >10',bk.loc[diff>10,'ntaname'].to_list())