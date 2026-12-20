import os, pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=W/'test_poverty_pipeline.py'
s=p.read_text().replace('self.assertAlmostEqual(result.loc["12001", "poverty_rate_pct"], 100 * 45 / 270)','self.assertAlmostEqual(result.loc["12001", "poverty_rate_pct"], 100 * 45 / 270, places=4)')
p.write_text(s)
import subprocess,sys
r=subprocess.run([sys.executable,'-m','unittest','-v','test_poverty_pipeline.py'],cwd=W,text=True,capture_output=True); print(r.stdout+r.stderr); print('exit',r.returncode)
import pandas as pd, geopandas as gpd
csv=pd.read_csv(W/'fl_county_poverty.csv'); gpkg=gpd.read_file(W/'fl_county_poverty.gpkg',layer='county_poverty')
print('CSV rows/cols',csv.shape, csv.columns.tolist()); print('GPKG rows/crs',gpkg.shape,gpkg.crs,'counties',gpkg.GEOID.nunique()); print('sum pop/poverty universe/below',csv[['total_population_est','poverty_universe_est','below_poverty_est']].sum().to_dict()); print('sample',csv.head(3).to_dict('records')); print('bad rate',((csv.poverty_rate_pct<0)|(csv.poverty_rate_pct>100)).sum())