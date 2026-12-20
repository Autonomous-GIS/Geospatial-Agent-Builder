import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace("if king_pm.units.nunique(dropna=False) != 1:\n    raise ValueError('Unexpected mixture/missing units in 2024 King County records')", "if king_pm.units.nunique(dropna=False) != 1:\n    raise ValueError('Unexpected mixture/missing units in 2024 King County records')\nif king_pm.sample_duration.isna().any():\n    raise ValueError('Missing sample duration in 2024 King County records')")
s=s.replace("add('summary','2024 PM2.5 raw rows',len(king_pm),'rows',\n    'Includes multiple POCs/records at a physical site; not unique site-days.')", """add('summary','2024 PM2.5 sample duration categories',', '.join(sorted(king_pm.sample_duration.unique())),'as reported',
    'Mixed durations; calendar-date presence is not a 24-hour completeness measure.')
add('summary','2024 PM2.5 raw rows',len(king_pm),'rows',
    'Includes multiple POCs/records at a physical site; not unique location-dates.')""")
p.write_text(s)
