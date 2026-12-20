from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'poverty_pipeline.py'
s=p.read_text().replace('    return grouped[OUTPUT_FIELDS]\n','    return grouped[["GEOID", "n_tracts", "total_population_est",\n                    "poverty_universe_est", "below_poverty_est", "poverty_rate_pct"]]\n')
p.write_text(s)
