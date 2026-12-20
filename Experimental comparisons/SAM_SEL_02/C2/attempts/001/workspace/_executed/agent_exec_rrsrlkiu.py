import geopandas, pandas, numpy, scipy, esda, libpysal, json, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
mods={'geopandas':geopandas.__version__,'pandas':pandas.__version__,'numpy':numpy.__version__,'scipy':scipy.__version__,'esda':esda.__version__,'libpysal':libpysal.__version__}
p=ws/'analysis.md'; s=p.read_text(); s=s.replace('GeoPandas **1.1.1**, esda **2.9.0**, libpysal **4.14.1**','GeoPandas **1.2.0**, esda **2.9.0**, libpysal **4.14.1**')
p.write_text(s)
sp=ws/'skill_task_state.json'; obj=json.loads(sp.read_text()); obj['method']['software_versions']=mods; sp.write_text(json.dumps(obj,indent=2))
print(mods)
print('version corrected', 'GeoPandas **1.2.0**' in p.read_text())