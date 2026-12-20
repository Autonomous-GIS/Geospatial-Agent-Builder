from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.md'
s=p.read_text()
s=s.replace('These are descriptive, unweighted tract-level associations, not estimates of a causal effect.','These are descriptive, unweighted tract-level associations, not estimates of a causal effect. The displayed Pearson/Spearman p-values are conventional tests that do not adjust for spatial dependence between tracts; treat them as nominal rather than as spatially valid significance tests. The permutation-based spatial statistics below provide the spatial-inference evidence.')
s=s.replace('Correlation p-values are the conventional SciPy Pearson/Spearman tests across the 41 tracts.','Correlation p-values are conventional SciPy Pearson/Spearman tests across the 41 tracts and do not adjust for spatial dependence.')
p.write_text(s)
print('file size',p.stat().st_size)
print('qualification present','do not adjust for spatial dependence' in s)
