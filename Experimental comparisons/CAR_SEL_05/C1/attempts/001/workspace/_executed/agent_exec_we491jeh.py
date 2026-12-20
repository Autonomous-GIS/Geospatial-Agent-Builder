import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('Area-normalized line mileage; county labels show exact values. 2024 population is not the denominator.','Area-normalized line mileage; county labels round to 0.01 mi/sq mi. 2024 population is not the denominator.')
s=s.replace('The map labels each county with the exact density. `map_data.csv` preserves','The map labels each county rounded to 0.01 mi/sq mi; `map_data.csv` preserves')
s=s.replace('Results depend on source completeness and county attribution. They support screening and comparison, not an investment decision without local network, condition, demand, and access evidence.','Road and polygon vintages are not supplied; the population table is for 2024. Results depend on source completeness and county attribution. They support screening and comparison, not an investment decision without local network, condition, demand, and access evidence.')
p.write_text(s)
import subprocess,sys
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=180); print(r.returncode,r.stdout,r.stderr[-1000:])