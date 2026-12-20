import os,subprocess,sys,pandas as pd
w=os.environ['AGENT_WORKSPACE'];d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,w+'/analysis.py','--data-dir',d,'--output',w+'/results.csv'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
x=pd.read_csv(w+'/results.csv')
print(x.shape, x[['boundary_review_0m','boundary_review_10m','recorded_county_mismatch']].sum().to_dict(),x.distance_to_county_boundary_m.min())
note='''# Decision note: Travis County hospital boundary review

The analysis selects records whose **recorded** state is TX, county is Travis, and status is OPEN (case/whitespace normalized). It identifies 27 records. Selection is not based on coordinates, so a potentially misplaced record would remain visible for QA.

The Travis County polygon is selected from `counties.geojson` by county name and Texas FIPS state code. Hospital coordinates (longitude/latitude) and the polygon are projected to the local UTM zone (EPSG:32614); distance is measured to the polygon boundary in metres. `boundary_review_0m` and `boundary_review_10m` are inclusive proximity flags (distance ≤ 0 m or ≤ 10 m), on either side of the boundary. `inside_or_on_county` and `recorded_county_mismatch` separately report polygon coverage; they do not change which hospitals are returned. Missing/invalid coordinates produce null distance/flags.

**Result:** 0 of 27 records are flagged at 0 m; 0 of 27 at 10 m. All 27 points are covered by the Travis polygon. The nearest is about 3,733 m from the boundary. Thus expanding the proximity review tolerance from 0 m to 10 m changes no flags. These checks assess recorded coordinates against the supplied boundary only; they do not verify facility existence, status, coordinate accuracy, or source freshness.

Run with `python analysis.py --data-dir <input-dir> --output results.csv`. The reusable `identify_open_hospitals` function accepts state and county arguments and returns the full records with QA fields.
'''
open(w+'/decision_note.md','w').write(note)
print('note words',len(note.split()),'files',[(f,os.path.getsize(w+'/'+f)) for f in ['results.csv','decision_note.md','analysis.py']])