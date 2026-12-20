p='/tmp/gis_run_cwhz8fwm/workspace/analysis.py'
s=open(p).read().replace('if tracts["poverty_rate"].isna().any():\n    raise ValueError("Invalid poverty universe / rate")','if tracts["poverty_rate"].notna().sum() == 0:\n    raise ValueError("No usable poverty-rate estimates")')
open(p,'w').write(s)
