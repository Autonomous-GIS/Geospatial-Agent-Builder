import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
s=s.replace("CSV = OUT / 'brooklyn_facilities_analysis.csv'", "CSV = OUT / 'brooklyn_facilities_analysis.csv'\nREVIEW = OUT / 'brooklyn_facilities_review.csv'")
s=s.replace("flat.to_csv(CSV,index=False,encoding='utf-8',lineterminator='\\n')", "flat.to_csv(CSV,index=False,encoding='utf-8',lineterminator='\\n')\nreview_cols=['uid','facname','address','boro','nta2020','nta2020_spatial','ntaname_spatial','nta_join_status','longitude','latitude','xcoord','ycoord']\nreview=fac.loc[fac['nta_join_status'].ne('same_as_source'),review_cols].copy()\nreview.to_csv(REVIEW,index=False,encoding='utf-8',lineterminator='\\n')")
s=s.replace("'outputs':{'geopackage':GPKG.name,'flat_csv':CSV.name}", "'outputs':{'geopackage':GPKG.name,'flat_csv':CSV.name,'review_csv':REVIEW.name}")
s=s.replace("'facility_output_rows_csv':int(len(pd.read_csv(CSV,low_memory=False))),", "'facility_output_rows_csv':int(len(pd.read_csv(CSV,low_memory=False))),\n  'review_csv_rows':int(len(review)),")
s=s.replace("- `brooklyn_facilities_analysis.csv` — flat UTF-8 table with normalized attributes and `geometry_wkt_2263` for the point geometry.", "- `brooklyn_facilities_analysis.csv` — flat UTF-8 table with normalized attributes and `geometry_wkt_2263` for the point geometry.\n- `brooklyn_facilities_review.csv` — records needing attention due to missing geometry, no supplied NTA match, or a source/overlay NTA-code disagreement.")
s=s.replace("- Coordinate reference checked against all supplied lon/lat pairs.", "- Coordinate reference checked against all supplied lon/lat pairs.\n- Non-standard NTA/location records are listed in `brooklyn_facilities_review.csv` for targeted follow-up.")
p.write_text(s)
print('review implemented', "REVIEW =" in s, "review.to_csv" in s)
