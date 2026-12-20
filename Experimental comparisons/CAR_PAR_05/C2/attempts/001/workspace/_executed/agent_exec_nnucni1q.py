from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('from mapclassify import Quantiles, NaturalBreaks','from mapclassify import Quantiles, FisherJenks')
s=s.replace('np.random.seed(2024)\nj = NaturalBreaks(rates, k=N_CLASSES, initial=20)','j = FisherJenks(rates, k=N_CLASSES)')
s=s.replace('natural breaks (Jenks-style within-sample grouping)','natural breaks (exact Fisher–Jenks within-sample grouping)')
s=s.replace('natural breaks, both calculated','natural breaks (Fisher–Jenks), both calculated')
s=s.replace('Map B uses five natural-breaks groups','Map B uses five Fisher–Jenks natural-breaks groups')
p.write_text(s)
print('updated classifier to deterministic exact Fisher–Jenks')