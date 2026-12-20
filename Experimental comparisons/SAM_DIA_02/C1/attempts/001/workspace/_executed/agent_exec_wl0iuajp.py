import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_v75p0tax.py'; s=p.read_text()
s=s.replace("wide=site_day.pivot(index=['county_fips','site_num','month_day'],columns='year',values='site_day_mean_ug_m3').reset_index()\npaired=wide.dropna(subset=[2023,2024]).copy()\npaired['delta']=paired[2024]-paired[2023]", "wide=site_day.pivot(index=['county_fips','site_num','month_day'],columns='year',values='site_day_mean_ug_m3').reset_index()\nwide=wide.rename(columns={2023:'2023',2024:'2024'})\npaired=wide.dropna(subset=['2023','2024']).copy()\npaired['delta']=paired['2024']-paired['2023']")
p.write_text(s)
exec(compile(s,str(p),'exec'))