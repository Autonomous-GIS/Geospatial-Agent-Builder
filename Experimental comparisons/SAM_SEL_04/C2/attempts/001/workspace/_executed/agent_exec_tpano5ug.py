import os, pathlib, pandas as pd, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'results.csv',dtype={'tract_geoid':str})
print(r.shape, r.groupby('adjacency').agg(rows=('tract_geoid','size'),groups=('group_id','nunique'),group_sizes=('group_size',lambda s: sorted(s.unique()))).to_dict())
print('group summary')
for (m,gid),x in r.groupby(['adjacency','group_id']): print(m,gid,len(x), ','.join(x.tract_geoid))
# Structural checks
assert len(r)==40 and r.groupby('adjacency').tract_geoid.nunique().eq(20).all()
assert not r.duplicated(['adjacency','tract_geoid']).any()
assert r.groupby(['adjacency','group_id']).group_size.nunique().eq(1).all()
# compare memberships across methods
sets={m:{frozenset(x.tract_geoid) for _,x in d.groupby('group_id')} for m,d in r.groupby('adjacency')}
print('same memberships',sets['shared_edge']==sets['corner_inclusive'])
