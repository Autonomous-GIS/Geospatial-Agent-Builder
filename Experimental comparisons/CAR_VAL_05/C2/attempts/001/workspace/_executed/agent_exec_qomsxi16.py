from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('assert eligible.pm25_daily_mean.notna().all() and np.isfinite(eligible.pm25_daily_mean).all()\nassert eligible.pm25_daily_mean.ge(0).all()', 'assert eligible.pm25_daily_mean.notna().all() and np.isfinite(eligible.pm25_daily_mean).all()\nassert not eligible.duplicated(KEY + ["date_local", "poc"]).any(), "Multiple eligible daily records within a POC-day; resolve channel grain first"\nassert eligible.pm25_daily_mean.ge(0).all()')
p.write_text(s)
print('assertion added')