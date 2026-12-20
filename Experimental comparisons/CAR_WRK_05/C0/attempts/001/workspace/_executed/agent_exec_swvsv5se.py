import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read()
s=s.replace("Site values: average multiple POCs within site-day first, then average available\nsite-days within calendar 2024 (unweighted by date gaps). No spatial interpolation.", "Site values: retain one record per POC/site-day (largest observation_count), average POCs\nwithin site-day, then average available site-days in 2024. No spatial interpolation.")
old="""# Coordinate/site identity, then POC-combine before taking site-day mean.
site_coords=d.groupby('site_num')[['latitude','longitude']].nunique()
if (site_coords>1).any().any(): raise ValueError('Site number has inconsistent coordinates')
daily=(d.groupby(['site_num','latitude','longitude','date_local'],as_index=False)
         .agg(daily_pm25=('pm25_daily_mean','mean'),poc_count=('poc','nunique')))
summary=(daily.groupby(['site_num','latitude','longitude'],as_index=False)
         .agg(annual_site_day_mean=('daily_pm25','mean'),valid_days=('daily_pm25','count'),
              first_date=('date_local','min'),last_date=('date_local','max'),
              max_pocs_on_day=('poc_count','max')))
summary['source_duration_types']=summary.site_num.map(d.groupby('site_num').sample_duration.apply(lambda x: '; '.join(sorted(set(x.astype(str))))))
"""
new="""# Coordinate/site identity. Some POC/date pairs contain parallel hourly and
# block-average summaries of the same data. Keep the row with most observations
# (tie: prefer 1 HOUR, then 24 HOUR, then 24-HR BLK AVG) to avoid double-counting.
site_coords=d.groupby('site_num')[['latitude','longitude']].nunique()
if (site_coords>1).any().any(): raise ValueError('Site number has inconsistent coordinates')
rank={'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2}
d['_duration_rank']=d.sample_duration.map(rank).fillna(9)
d=d.sort_values(['observation_count','_duration_rank'],ascending=[False,True])
pocday=d.drop_duplicates(['site_num','poc','date_local'],keep='first').copy()
daily=(pocday.groupby(['site_num','latitude','longitude','date_local'],as_index=False)
         .agg(daily_pm25=('pm25_daily_mean','mean'),poc_count=('poc','nunique')))
summary=(daily.groupby(['site_num','latitude','longitude'],as_index=False)
         .agg(annual_site_day_mean=('daily_pm25','mean'),valid_days=('daily_pm25','count'),
              first_date=('date_local','min'),last_date=('date_local','max'),
              max_pocs_on_day=('poc_count','max')))
summary['source_duration_types']=summary.site_num.map(pocday.groupby('site_num').sample_duration.apply(lambda x: '; '.join(sorted(set(x.astype(str))))))
"""
if old not in s: print('old not found')
else: s=s.replace(old,new)
s=s.replace("axins.set_xticks([]); axins.set_yticks([])", "axins.set_xticks([]); axins.set_yticks([]); axins.set_xlabel(''); axins.set_ylabel('')")
s=s.replace("'Markers = monitoring locations; labels show site number and 2024 mean (µg/m³).\\n'", "'Markers = monitoring locations; labels show site number and 2024 mean (µg/m³).\\n'")
open(p,'w').write(s)
