import os,csv,re
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
with (w/'elevation_by_cover.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==2
n=[int(x['cell_count']) for x in rows]
mean=[float(x['mean_elevation_source_units']) for x in rows]
assert n==[1195915,1769118] and sum(n)==2965033
assert abs((mean[0]-mean[1])-(-7.990957927510436))<1e-12
text=(w/'analysis_audit.md').read_text()
assert 'Python 3.11.17' in text and '{platform.' not in text and '1,195,915' in text and '1,769,118' in text
print('Final artifact checks passed:',n,mean,'difference',mean[0]-mean[1],'audit bytes',len(text))