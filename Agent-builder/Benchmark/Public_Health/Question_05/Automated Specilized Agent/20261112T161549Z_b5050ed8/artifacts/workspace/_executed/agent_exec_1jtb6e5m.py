import pandas as pd,os,re,numpy as np
p=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'places_nyc_tracts.csv'))
c=p.casthma_crude95ci
parsed=c.astype(str).str.extract(r'\(?\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)?')
lo=pd.to_numeric(parsed[0],errors='coerce'); hi=pd.to_numeric(parsed[1],errors='coerce'); width=hi-lo
print({'n_ci_parsed':int(width.notna().sum()),'n_ci_missing':int(width.isna().sum()),'median_width_pp':float(width.median()),'mean_width_pp':float(width.mean()),'p10_width':float(width.quantile(.1)),'p90_width':float(width.quantile(.9)),'min_width':float(width.min()),'max_width':float(width.max()),'estimate_outside_ci':int(((p.casthma_crudeprev<lo)|(p.casthma_crudeprev>hi)).sum())})
