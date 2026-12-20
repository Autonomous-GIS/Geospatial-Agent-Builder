import pandas as pd,numpy as np,os
from pathlib import Path
from scipy.stats import pearsonr,spearmanr
D=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'tract_roads_population.csv',dtype={'GEOID':str})
x=D.road_concentration_km_per_km2.to_numpy(); y=D.population_density_per_km2.to_numpy()
lop=[]; los=[]
for i in range(len(D)):
 mask=np.arange(len(D))!=i; lop.append(pearsonr(x[mask],y[mask]).statistic); los.append(spearmanr(x[mask],y[mask]).statistic)
print('leave one out Pearson range',min(lop),max(lop),'Spearman',min(los),max(los))
for n in [1,3,5]:
 ix=D.nsmallest(n,'land_area_km2').index.to_numpy(); keep=np.ones(len(D),bool);keep[ix]=False
 print('drop smallest area n',n,'GEOIDs',D.loc[ix,'GEOID'].tolist(),'Pearson',pearsonr(x[keep],y[keep]).statistic,'Spearman',spearmanr(x[keep],y[keep]).statistic)
