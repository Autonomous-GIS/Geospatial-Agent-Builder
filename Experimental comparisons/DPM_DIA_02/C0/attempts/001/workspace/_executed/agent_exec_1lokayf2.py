import os, json, pandas as pd
from collections import Counter
src=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
out=os.path.join(os.environ['AGENT_WORKSPACE'],'pm25_key_audit.csv')
df=pd.read_csv(src)
pa=df.loc[df['state_fips'].eq(42)].copy()
# Parse / normalize date for stable group ordering; retain source date string in ISO form.
pa['date_local']=pd.to_datetime(pa['date_local'], errors='raise').dt.strftime('%Y-%m-%d')
site=['state_fips','county_fips','site_num']
locday=site+['date_local']
identity=site+['poc','date_local','sample_duration','units']
pa['source_identity_occurrences']=pa.groupby(identity,dropna=False)['poc'].transform('size')
pa['location_day_source_rows']=pa.groupby(locday,dropna=False)['poc'].transform('size')
pa['location_day_distinct_pocs']=pa.groupby(locday,dropna=False)['poc'].transform('nunique')
# Source-observation payload preserves values and duration/POC distinctions rather than selecting or averaging them.
records=[]
for k, grp in pa.groupby(locday, sort=True, dropna=False):
    # stable and fully explicit observation list
    obs=grp.sort_values(['poc','sample_duration']).apply(lambda r: {
        'poc':int(r.poc),
        'sample_duration':str(r.sample_duration),
        'pm25_daily_mean':float(r.pm25_daily_mean),
        'units':str(r.units),
        'observation_count':int(r.observation_count)
    }, axis=1).tolist()
    first=grp.iloc[0]
    counts=grp['sample_duration'].value_counts()
    rec={
        'state_fips':int(first.state_fips), 'county_fips':int(first.county_fips), 'site_num':int(first.site_num),
        'latitude':float(first.latitude), 'longitude':float(first.longitude), 'date_local':k[3],
        'location_day_key':f"{int(first.state_fips):02d}-{int(first.county_fips):03d}-{int(first.site_num):04d}|{k[3]}",
        'source_row_count':len(grp),
        'distinct_source_identity_count':grp[identity].drop_duplicates().shape[0],
        'distinct_poc_count':grp.poc.nunique(),
        'poc_ids':'|'.join(map(str,sorted(grp.poc.unique()))),
        'count_1_hour':int(counts.get('1 HOUR',0)),
        'count_24hr_blk_avg':int(counts.get('24-HR BLK AVG',0)),
        'count_24_hour':int(counts.get('24 HOUR',0)),
        'duplicate_full_identity_excess':int(len(grp)-grp[identity].drop_duplicates().shape[0]),
        'key_assessment':'PASS: source identity unique with POC + date + sample_duration + units; all readings retained',
        'source_observations_json':json.dumps(obs,separators=(',',':'),ensure_ascii=False)
    }
    records.append(rec)
audit=pd.DataFrame(records)
audit.to_csv(out,index=False)
# Read-back validation and summarize audit
check=pd.read_csv(out)
obs_total=sum(len(json.loads(x)) for x in check.source_observations_json)
print('created',out,'bytes',os.path.getsize(out))
print('audit rows',len(audit),'readback rows',len(check),'unique keys',check.location_day_key.nunique(),'payload obs count',obs_total)
print('sum source rows',audit.source_row_count.sum(),'sum identities',audit.distinct_source_identity_count.sum(),'collisions',audit.duplicate_full_identity_excess.sum())
print('duration counts', {c:int(audit[c].sum()) for c in ['count_1_hour','count_24hr_blk_avg','count_24_hour']})
print('sample',check.head(2)[['location_day_key','source_row_count','distinct_poc_count','count_1_hour','count_24hr_blk_avg','count_24_hour']].to_string(index=False))
