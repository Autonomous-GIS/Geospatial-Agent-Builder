import geopandas as gpd, matplotlib.pyplot as plt, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; ws=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(p); f=g[g.STATEFP.astype(str).str.zfill(2)=='12'].to_crs('EPSG:3086').copy()
f['si']=f.geometry.length/(4*f.geometry.area**0.5)
fig,ax=plt.subplots(figsize=(8,8)); f.plot(column='si',ax=ax,cmap='OrRd',legend=True,edgecolor='#444',linewidth=.25,legend_kwds={'label':'P / (4√A), projected planar'})
for name in ['Monroe','Franklin','Pinellas','Escambia','Lee']:
 r=f[f.NAME==name]
 if len(r):
  pt=r.geometry.representative_point().iloc[0]; ax.annotate(name,(pt.x,pt.y),fontsize=7,ha='center')
ax.set_title('Florida county shape screening index (diagnostic)'); ax.set_axis_off(); fig.tight_layout()
out=ws/'diagnostic_shape.png'; fig.savefig(out,dpi=160); print(out)