import os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text()
s=s.replace("raster_extent=rasterio.windows.bounds(win,src.transform)", "left,bottom,right,top=rasterio.windows.bounds(win,src.transform)\n    # matplotlib.imshow expects (left, right, bottom, top), unlike rasterio.bounds.\n    raster_extent=(left,right,bottom,top)")
s=s.replace("offsets={30:(3500,3500),57:(-10000,-3500),69:(2500,-5000),80:(6500,1000)}", "offsets={30:(8500,8500),57:(-11000,-6500),69:(8500,-6500),80:(11000,1000)}")
s=s.replace("for row in pts.itertuples():\n    ax.annotate(str(int(row.site_num)),(row.geometry.x,row.geometry.y),xytext=(4,4),textcoords='offset points',\n                fontsize=7.5,weight='bold',color='#111',zorder=6)", "site_offsets={30:(10,10),57:(-30,-10),69:(10,-14),80:(16,2)}\nfor row in pts.itertuples():\n    dx,dy=site_offsets.get(int(row.site_num),(8,8))\n    ax.annotate(str(int(row.site_num)),(row.geometry.x,row.geometry.y),xytext=(dx,dy),textcoords='offset points',\n                fontsize=8,weight='bold',color='#111',zorder=6,\n                bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none',alpha=.9),\n                arrowprops=dict(arrowstyle='-',color='#222',lw=.65))")
p.write_text(s)
