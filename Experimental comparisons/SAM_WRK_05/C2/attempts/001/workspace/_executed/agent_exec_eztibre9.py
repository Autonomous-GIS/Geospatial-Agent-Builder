from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py';s=p.read_text()
s=s.replace("if p.empty or p.GEOID.isna().any() or p.total_population_est.isna().any() or p.poverty_rate.isna().any():\n        raise ValueError('Pinal tract/ACS join or poverty data incomplete; inspect before interpreting.')", "if p.empty or p.GEOID.isna().any() or p.total_population_est.isna().any() or p.poverty_rate.notna().sum() == 0:\n        raise ValueError('Pinal tract/ACS join or poverty data incomplete; inspect before interpreting.')\n    # Tracts with a zero/missing poverty universe are retained in the inventory but\n    # not eligible for rate ranking/screening. Their count is reported in the note.")
p.write_text(s)
