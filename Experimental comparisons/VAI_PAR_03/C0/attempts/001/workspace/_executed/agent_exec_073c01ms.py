import os, subprocess
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('import pandas as pd\n','import pandas as pd\nimport geopandas as gpd\n').replace('geo = pd.read_file(', 'geo = gpd.read_file(')
open(p,'w').write(s)
r=subprocess.run(['python',p],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)