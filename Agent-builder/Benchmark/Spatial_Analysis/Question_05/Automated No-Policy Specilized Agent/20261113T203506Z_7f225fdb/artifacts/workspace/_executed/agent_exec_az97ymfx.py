import geopandas as gpd, os
from scipy.stats import false_discovery_control
p=os.path.join(os.environ['AGENT_WORKSPACE'],'older_resident_spatial_autocorrelation.gpkg')
g=gpd.read_file(p)
g['local_p_BH_all_114']=false_discovery_control(g.local_p_perm.to_numpy(),method='bh')
g['high_high_FDR05_all_114']=(g.local_quadrant=='High-High')&(g.local_p_BH_all_114<.05)
print('Combined family local HH',int(g.high_high_FDR05_all_114.sum()))
print(g.loc[g.high_high_FDR05_all_114,['borough','ntaname','local_p_perm','local_p_BH_all_114']].to_string(index=False))
g.to_file(p,layer='nta_local_moran',driver='GPKG',mode='w')