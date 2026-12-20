import os
f=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(f).read().replace('import matplotlib.pyplot as plt\n','import matplotlib.pyplot as plt\nimport matplotlib.patheffects as path_effects\n').replace('CRS_METRIC = "EPSG:5070"  # consistent CONUS equal-area projected measurement','CRS_METRIC = "EPSG:32610"  # WGS84 / UTM zone 10N, suitable statewide regional length measurement').replace('fontsize=5.7,\n                color="#15212b", path_effects=None)','fontsize=5.7,\n                color=("white" if row["class"] >= 3 else "#15212b"),\n                path_effects=[path_effects.withStroke(linewidth=1.25, foreground=("#102033" if row["class"] >= 3 else "white"))])').replace('Length measured in EPSG:5070.','Length measured in EPSG:32610.')
open(f,'w').write(s)
