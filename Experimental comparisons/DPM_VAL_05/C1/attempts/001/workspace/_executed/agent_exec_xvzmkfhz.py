from pathlib import Path
import os,pandas as pd,geopandas as gpd
w=Path(os.environ['AGENT_WORKSPACE'])
for n in ['validated_tracts.gpkg','coverage_audit.csv','decision_note.md','analysis.py']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
a=pd.read_csv(w/'coverage_audit.csv')
g=gpd.read_file(w/'validated_tracts.gpkg')
print('words',len((w/'decision_note.md').read_text().split()),'tracts',len(g),'unique',g.GEOID.nunique(),'valid_geom',g.geometry.is_valid.all(),'usable',int(g.usable_both.sum()))
print(a.loc[a.category.isin(['UNMATCHED_GEOMETRY','ACS_RECORDS_WITHOUT_TRACT_GEOMETRY','USABLE_FOR_BOTH_COMPARISONS','EXCLUDED_INCOME_MISSING_ONLY','EXCLUDED_BOTH_ESTIMATES']),['category','tract_count','population_est','land_area_m2','population_share_pct','land_area_share_pct']].to_string(index=False))