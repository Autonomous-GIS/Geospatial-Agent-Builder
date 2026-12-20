import os, pathlib, csv
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['facility_inventory_a.csv','facility_inventory_b.csv']:
 print('\n###',f); print((root/f).read_text())
p=root/'facilities_brooklyn.csv'
with p.open(newline='',encoding='utf-8-sig') as fh:
 r=csv.reader(fh); header=next(r); rows=[next(r) for _ in range(3)]
 print('\nHEADER',header); print('SAMPLES'); [print(x) for x in rows]
