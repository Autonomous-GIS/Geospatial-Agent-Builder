from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
old='''    all_counts = d.groupby("county_fips").agg(sites=("site_num", "nunique"),
                     site_days=("value", "size"), dates=("date_local", "nunique"))
    for c, name in COUNTIES.items():
'''
new='''    all_counts = d.groupby("county_fips").agg(sites=("site_num", "nunique"),
                     site_days=("value", "size"), dates=("date_local", "nunique"))
    for c, name in COUNTIES.items():
        if c not in set(d.county_fips.unique()):
            emit("availability", duration, name, None, 0, 0, 0,
                 coverage="no records",
                 note="No observations in the supplied input for this duration/county; no contrast possible.")
    for c, name in COUNTIES.items():
'''
assert old in s
p.write_text(s.replace(old,new))