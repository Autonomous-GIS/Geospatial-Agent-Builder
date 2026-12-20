import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('''# Use only the 24-hour block-average series: 1 HOUR is an overlapping
# representation of the continuous daily mean, while 24 HOUR is an
# intermittent filter series. The uniform block-average series is present
# across all monitored stations and avoids counting parallel duration records.
''','''# Prefer the continuous 24-hour block-average record. Where it is absent at a
# site/date, use a 24 HOUR record as a fallback. 1 HOUR is an overlapping
# representation of the continuous daily mean, not an independent daily sample.
''')
s=s.replace('''            & (df["sample_duration"] == "24-HR BLK AVG")].copy()
wa["pm25_daily_mean"]''','''            & (df["sample_duration"].isin(["24-HR BLK AVG", "24 HOUR"]))].copy()
wa["pm25_daily_mean"]''')
s=s.replace('''# POCs at a single AQS site/date are parallel channels, not separate county
# days. Collapse them to one site-day value before computing either metric.
site_day = (wa.groupby(["county_fips", "site_num", "date_local"], as_index=False)
              .agg(site_day_pm25=("pm25_daily_mean", "mean"),
                   n_poc_records=("pm25_daily_mean", "size")))''','''# Prefer a block-average duration when both types exist at the same site/date;
# otherwise retain the 24 HOUR sample. POCs at one site/date are parallel
# channels, not separate county days, so average selected POCs to one site-day.
wa["duration_priority"] = wa["sample_duration"].map({"24-HR BLK AVG": 0, "24 HOUR": 1})
wa["best_duration_priority"] = wa.groupby(
    ["county_fips", "site_num", "date_local"])["duration_priority"].transform("min")
wa = wa.loc[wa["duration_priority"] == wa["best_duration_priority"]]
site_day = (wa.groupby(["county_fips", "site_num", "date_local"], as_index=False)
              .agg(site_day_pm25=("pm25_daily_mean", "mean"),
                   n_daily_records_used=("pm25_daily_mean", "size")))''')
s=s.replace('''    n_24hr_block_records=("n_poc_records", "sum"),''','''    n_daily_records_used=("n_daily_records_used", "sum"),''')
s=s.replace('''["n_monitoring_sites", "n_site_days", "n_monitored_dates", "n_24hr_block_records"]''','''["n_monitoring_sites", "n_site_days", "n_monitored_dates", "n_daily_records_used"]''')
s=s.replace('''                 "coverage_pct", "n_24hr_block_records"]]''','''                 "coverage_pct", "n_daily_records_used"]]''')
open(p,'w').write(s)
