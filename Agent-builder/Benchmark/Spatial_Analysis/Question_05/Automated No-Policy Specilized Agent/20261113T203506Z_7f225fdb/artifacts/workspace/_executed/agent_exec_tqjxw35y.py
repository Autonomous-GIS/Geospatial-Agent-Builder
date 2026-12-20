import geopandas as gpd,pandas as pd,os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); gp=ws/'older_resident_spatial_autocorrelation.gpkg'; csv=ws/'older_resident_local_statistics.csv'; st=ws/'skill_task_state.json'
g=gpd.read_file(gp)
g['local_p_BH_all_114']=__import__('scipy').stats.false_discovery_control(g.local_p_perm.to_numpy(),method='bh')
g['high_high_FDR05_all_114']=(g.local_quadrant=='High-High')&(g.local_p_BH_all_114<.05)
g.drop(columns='geometry').to_csv(csv,index=False)
d=json.load(open(st));d['method'] += ' Benjamini-Hochberg was also applied jointly across all 114 local tests to give a conservative cross-borough local-cluster screen.'
d['results_local_FDR_joint_across_114']={'alpha':0.05,'significant_high_high_units':g.loc[g.high_high_FDR05_all_114,'ntaname'].tolist(),'borough_and_name':g.loc[g.high_high_FDR05_all_114,['borough','ntaname']].to_dict('records'),'count':int(g.high_high_FDR05_all_114.sum())}
d['artifacts']['local_stats_csv']=str(csv);d['validation']['readback_features']=len(g);d['validation']['readback_geometry_valid']=bool(g.geometry.is_valid.all())
st.write_text(json.dumps(d,indent=2))
print('updated',len(g),'joint_fdr_hh',int(g.high_high_FDR05_all_114.sum()))