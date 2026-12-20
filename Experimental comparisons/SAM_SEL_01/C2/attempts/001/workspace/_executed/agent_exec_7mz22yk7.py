import json,os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); jp=ws/'king_spatial_pattern.json'; j=json.loads(jp.read_text())
s=j['global_test']['spatial_weights'];s.pop('symmetric',None);s['adjacency_symmetric']=True;s['row_standardized_matrix_symmetric']=False
j['local_moran_exploration']['method']='Conditional local Moran I; row-standardized Queen weights; 9,999 conditional permutations per tract; seed 20250620. Local permutation p_sim values use the one-sided conditional permutation convention; Benjamini-Hochberg FDR was applied over all 494 tract tests at q <= 0.05.'
jp.write_text(json.dumps(j,indent=2,allow_nan=False)+'\n')
mp=ws/'methods.md';m=mp.read_text().replace('There are no islands; the graph has two components (492 and 2 tracts).','There are no islands; the graph has two components (492 and 2 tracts). The binary neighbor relation is symmetric, while row-standardization gives a generally asymmetric numeric weights matrix when neighbor counts differ.')
m=m.replace('A predeclared alternative weights sensitivity used Rook contiguity','A companion weights sensitivity used Rook contiguity')
m=m.replace('A conditional-permutation Local Moran analysis was also run with Queen weights and 9,999 permutations per tract.','A conditional-permutation Local Moran analysis was also run with Queen weights and 9,999 permutations per tract; local `p_sim` uses the one-sided conditional permutation convention.')
mp.write_text(m)
# final checks
j2=json.loads(jp.read_text())
assert j2['global_test']['spatial_weights']['adjacency_symmetric'] and not j2['global_test']['spatial_weights']['row_standardized_matrix_symmetric']
assert 'one-sided' in j2['local_moran_exploration']['method']
print('Updated and parsed; artifacts',[(x.name,x.stat().st_size) for x in [jp,ws/'tract_spatial_context.csv',mp]])