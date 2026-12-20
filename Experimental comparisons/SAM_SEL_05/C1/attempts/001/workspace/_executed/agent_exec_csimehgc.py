import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read()
old="""site_stats = site_stats.merge(coords, on='site_num').merge(spread, on='site_num')

# Check sites against supplied King County boundary, and perform metric buffer geometry in raster CRS.
"""
new="""site_stats = site_stats.merge(coords, on='site_num').merge(spread, on='site_num')
# Temporal-support sensitivity: keep only full-day records, excluding 1-hour sample-duration rows.
# Average available full-day values per site-day and then weight observed dates equally.
full_day = df[df.sample_duration.isin(['24 HOUR', '24-HR BLK AVG'])]
full_day_site = (full_day.groupby(['site_num', 'date'], as_index=False)
                 .agg(day_mean=('pm25_daily_mean', 'mean'))
                 .groupby('site_num', as_index=False)
                 .agg(pm25_mean_24h_only=('day_mean', 'mean'), observed_days_24h_only=('date', 'nunique')))
site_stats = site_stats.merge(full_day_site, on='site_num', how='left')

# Check sites against supplied King County boundary, and perform metric buffer geometry in raster CRS.
"""
assert old in s
s=s.replace(old,new)
old2="""stats['n_sites'] = n

# Add the common analysis summary to each site row so results.csv remains one row per site.
"""
new2="""stats['n_sites'] = n
# Compare association when using 24-hour-duration observations only.
y24 = site_stats.pm25_mean_24h_only.to_numpy(float)
rho24, p24, r24, pr24 = assoc(y24, x)
stats['spearman_rho_1000m_24h_only'] = rho24
stats['spearman_exact_p_1000m_24h_only'] = p24
stats['pearson_r_1000m_24h_only'] = r24
stats['pearson_p_1000m_24h_only'] = pr24

# Add the common analysis summary to each site row so results.csv remains one row per site.
"""
assert old2 in s
s=s.replace(old2,new2)
s=s.replace("'mean_observed_days': float(site_stats.observed_days.mean()),", "'mean_observed_days': float(site_stats.observed_days.mean()),\n  'full_day_only_association': {k: stats[k] for k in ['spearman_rho_1000m_24h_only','spearman_exact_p_1000m_24h_only','pearson_r_1000m_24h_only','pearson_p_1000m_24h_only']},\n  'full_day_only_observed_days_min': int(site_stats.observed_days_24h_only.min()),\n  'full_day_only_observed_days_max': int(site_stats.observed_days_24h_only.max()),")
open(p,'w').write(s)
import subprocess,sys
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=180); print(r.returncode,r.stderr[:2000]); print(r.stdout[-1100:])