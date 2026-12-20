import subprocess,os,pathlib,pandas as pd,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('run',p.returncode,p.stdout,p.stderr)
d=pd.read_csv(ws/'boundary_diagnosis.csv',dtype={'GEOID':str})
print('counts',d.record_type.value_counts().to_dict(),'tract GEOIDs',d[d.record_type=='tract'].GEOID.nunique())
print(d[(d.record_type=='summary') & d.diagnostic.isin(['county_geometry_area','tract_union_area_all','intersection_all_tracts_and_county','county_uncovered_by_tract_union','all_tract_union_outside_county','tract_union_outside_excluding_9900','county_area_covered_by_tracts','tracts_gpkg_last_change','counties_geojson_collection_name'])][['diagnostic','value','unit']].to_string(index=False))
print('note_words',len((ws/'decision_note.md').read_text().split()))
print('csv size', (ws/'boundary_diagnosis.csv').stat().st_size,'script size',(ws/'analysis.py').stat().st_size)