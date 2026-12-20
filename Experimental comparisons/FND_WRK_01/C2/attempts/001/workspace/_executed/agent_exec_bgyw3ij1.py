import os,re
from pathlib import Path
import pandas as pd, geopandas as gpd
out=Path(os.environ['AGENT_WORKSPACE'])
text=(out/'methods.md').read_text()
code=re.search(r'```python\n(.*?)\n```',text,re.S).group(1)
exec(compile(code,'methods_embedded_reproduction.py','exec'),{})
csv=pd.read_csv(out/'monitored_counties_2024.csv',dtype={'county_fips':str})
g=gpd.read_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024')
assert len(csv)==len(g)==12
assert csv.county_fips.tolist()==g.county_fips.tolist()
assert csv.peak_daily_mean_ug_m3.iloc[0]==76.916667
assert csv.county_name.iloc[:3].tolist()==['Pierce','Yakima','Okanogan']
print('embedded reproduction passed; files read back:',len(csv),'counties',len(g),'features; top:',csv.county_name.iloc[:3].tolist())
