import os,pathlib,subprocess,sys,csv
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text().replace('diff_cells_vs_county','developed_diff_cells_vs_county').replace('diff_area_km2_vs_county','developed_diff_area_km2_vs_county'); p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print(r.returncode,r.stdout)
with (W/'tract_reconciliation.csv').open() as f:
 rows=list(csv.DictReader(f))
print(list(rows[0]),'rows',len(rows),'last diff',rows[-1]['developed_diff_cells_vs_county'],rows[-1]['developed_diff_area_km2_vs_county'])
