import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read(); s=s.replace("d=df[(df.state_fips==53)&(df.county_fips==33)&(df.date_local.dt.year==2024)&\n     (df.sample_duration.astype(str).str.upper()=='24 HOUR')].copy()", "d=df[(df.state_fips==53)&(df.county_fips==33)&(df.date_local.dt.year==2024)].copy()")
s=s.replace("summary['units']='µg/m³'", "summary['source_duration_types']=summary.site_num.map(d.groupby('site_num').sample_duration.apply(lambda x: '; '.join(sorted(set(x.astype(str))))))\nsummary['units']='µg/m³'")
s=s.replace("# King County, Washington; retain 24-hour PM2.5 observations in calendar 2024.", "# King County, Washington; use all supplied 2024 records in the daily-mean field.\n# Source sample durations are retained in the CSV because durations vary by POC/site.")
s=s.replace("if d.empty: raise ValueError('No matching 2024 King County 24-hour observations')", "if d.empty: raise ValueError('No matching 2024 King County observations')")
s=s.replace("Source: supplied pm25_daily.csv (24-hour records, 2024); county boundaries: counties.geojson.", "Source: supplied pm25_daily.csv (2024; source durations retained in CSV); county boundaries: counties.geojson.")
open(p,'w').write(s)
