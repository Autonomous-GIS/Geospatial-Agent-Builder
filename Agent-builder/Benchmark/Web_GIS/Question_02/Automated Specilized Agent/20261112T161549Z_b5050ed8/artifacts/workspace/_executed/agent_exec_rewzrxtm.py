from pathlib import Path
import os,json,re,collections
from shapely.geometry import shape
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'brooklyn_park_school_explorer.html'; text=p.read_text(encoding='utf-8')
m=re.search(r'const DATA=(\{.*?\});\n\(function',text,re.S); d=json.loads(m.group(1))
checks={}
for name in ('ntas','parks','schools'):
 fs=d[name]['features']; geoms=[shape(f['geometry']) for f in fs]
 checks[name]={'count':len(fs),'all_geometry_valid':all(g.is_valid and not g.is_empty for g in geoms),'geometry_types':dict(collections.Counter(g.geom_type for g in geoms))}
# source record reconciliation and geographic coordinate values
checks['record_totals']={'park_counts_sum':sum(f['properties']['parks'] for f in d['ntas']['features']),'school_counts_sum':sum(f['properties']['schools'] for f in d['ntas']['features']),'park_ids_unique':len({f['properties']['uid'] for f in d['parks']['features']})==628,'school_ats_unique':len({f['properties']['uid'] for f in d['schools']['features']})==600,'all_features_assigned':all(f['properties']['nta_code'] in {x['properties']['code'] for x in d['ntas']['features']} for k in ('parks','schools') for f in d[k]['features'])}
assert all(v['all_geometry_valid'] for k,v in checks.items() if k in ('ntas','parks','schools'))
assert checks['record_totals']['park_counts_sum']==628 and checks['record_totals']['school_counts_sum']==600
assert checks['record_totals']['park_ids_unique'] and checks['record_totals']['school_ats_unique'] and checks['record_totals']['all_features_assigned']
print(json.dumps(checks,indent=2))
print('size',p.stat().st_size)
