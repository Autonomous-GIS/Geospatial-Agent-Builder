from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE']); f=ws/'analysis.py'; s=f.read_text()
s=s.replace("if king_pm.empty:\n    raise ValueError('No 2024 King County PM2.5 rows found')\nsite_summary", """if king_pm.empty:
    raise ValueError('No 2024 King County PM2.5 rows found')
if king_pm.pm25_daily_mean.isna().any():
    raise ValueError('Missing 2024 King County PM2.5 measurement values')
if king_pm.units.nunique(dropna=False) != 1:
    raise ValueError('Unexpected mixture/missing units in 2024 King County records')
site_summary""")
s=s.replace("add('summary','2024 PM2.5 raw rows',len(king_pm),'rows',\n    'Includes multiple POCs/records at a physical site; not unique site-days.')", """add('summary','2024 PM2.5 raw rows with nonmissing value',int(king_pm.pm25_daily_mean.notna().sum()),'rows',
    f"All input rows have values; units: {king_pm.units.iloc[0]}; multiple POCs/records at physical sites.")
add('summary','2024 PM2.5 raw rows',len(king_pm),'rows',
    'Includes multiple POCs/records at a physical site; not unique site-days.')""")
f.write_text(s)
