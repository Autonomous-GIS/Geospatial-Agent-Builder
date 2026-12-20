import os,sys,subprocess,json
from pathlib import Path
import pandas as pd
out=Path(os.environ['AGENT_WORKSPACE']); sys.path.insert(0,str(out))
res=pd.read_csv(out/'results.csv')
print('csv rows',len(res),'unique ids',res.county_geoid.nunique(),'nulls',res.isna().sum().to_dict())
print('total clip',res.mapped_road_km.sum(),'source',res.source_county_geoid_km.sum(),'sum absolute discrepancies',res.source_minus_clipped_km.abs().sum(),'max abs',res.source_minus_clipped_km.abs().max(),'count >1km',(res.source_minus_clipped_km.abs()>1).sum())
print('relative aggregate net %',100*(res.source_county_geoid_km.sum()-res.mapped_road_km.sum())/res.source_county_geoid_km.sum())
print('largest +',res.nlargest(3,'source_minus_clipped_km')[['county_geoid','county_name','mapped_road_km','source_county_geoid_km','source_minus_clipped_km']].to_dict('records'))
print('largest -',res.nsmallest(3,'source_minus_clipped_km')[['county_geoid','county_name','mapped_road_km','source_county_geoid_km','source_minus_clipped_km']].to_dict('records'))
p=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=out,text=True,capture_output=True,timeout=120)
print('pytest status',p.returncode,'stdout',p.stdout,'stderr',p.stderr)
