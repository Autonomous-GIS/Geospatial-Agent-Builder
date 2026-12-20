import os, subprocess,sys,hashlib,json
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
files=['tx_county_services.csv','tx_county_services.gpkg','build_services.py']
print('existence/sizes',[(x,(w/x).exists(),(w/x).stat().st_size if (w/x).exists() else None) for x in files])
# Read artifacts and re-run builder for an independent reproducibility check.
c0=pd.read_csv(w/'tx_county_services.csv',dtype={'GEOID':str})
g0=gpd.read_file(w/'tx_county_services.gpkg',layer='tx_county_services')
p=subprocess.run([sys.executable,str(w/'build_services.py'),'--input-dir',str(d),'--output-dir',str(w)],capture_output=True,text=True)
print('rerun',p.returncode,p.stdout.strip(),p.stderr[-800:])
c1=pd.read_csv(w/'tx_county_services.csv',dtype={'GEOID':str}); g1=gpd.read_file(w/'tx_county_services.gpkg',layer='tx_county_services')
print('CSV determinism',c0.equals(c1),'GPKG row/CRS',len(g1),g1.crs,'valid',bool(g1.geometry.is_valid.all()),'empty',int(g1.geometry.is_empty.sum()))
print('county keys',len(c1),c1.GEOID.nunique(),c1.GEOID.min(),c1.GEOID.max(),'null required',c1[['population_2024','hospital_count','open_hospital_count','closed_hospital_count']].isna().sum().to_dict())
print('summaries',{'pop':int(c1.population_2024.sum()),'hospitals':int(c1.hospital_count.sum()),'open':int(c1.open_hospital_count.sum()),'closed':int(c1.closed_hospital_count.sum()),'bed_reported_all':float(c1.beds_reported_all_hospitals.sum(min_count=1)),'bed_open_reported':float(c1.beds_reported_open_hospitals.sum(min_count=1)),'staff_reporters':int(c1.staff_reporting_hospital_count.sum()),'zero_hospital_counties':int((c1.hospital_count==0).sum())})
print('attribute schema parity', c1.columns.tolist()==[x for x in g1.columns if x!='geometry'])
