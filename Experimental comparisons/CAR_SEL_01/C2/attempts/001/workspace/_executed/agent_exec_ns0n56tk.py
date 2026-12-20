from pathlib import Path
import os,pandas as pd,json,geopandas as gpd,numpy as np
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
print('FILES',[(p.name,p.exists(),p.stat().st_size if p.exists() else None) for p in [ws/'miami_income_map.png',ws/'map_metadata.md',ws/'mapped_values.csv']])
print('METADATA\n',(ws/'map_metadata.md').read_text())
c=pd.read_csv(ws/'mapped_values.csv',dtype={'GEOID':'string','class_rank':'Int64'})
print('\nCSV rows/unique IDs',len(c),c.GEOID.nunique(),'null GEOID',c.GEOID.isna().sum(),'income nonnull',c.median_household_income_usd_est.notna().sum(),'missing class',c.class_rank.isna().sum())
print('class counts',c.class_rank.value_counts().sort_index().to_dict())
print('class labels by rank',c.groupby('class_rank',dropna=True).class_label.unique().to_dict())
print('income range',c.median_household_income_usd_est.min(),c.median_household_income_usd_est.max())
print('PNG dims',Image.open(ws/'miami_income_map.png').size)
print('state gates',json.loads((ws/'skill_task_state.json').read_text())['validation_gates'])