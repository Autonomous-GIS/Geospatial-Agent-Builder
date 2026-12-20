import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("source_for_warp = np.where(valid, data, np.nan).astype('float32')\n    reproject(source_for_warp, display, src_transform=src_transform, src_crs=src.crs,\n              src_nodata=np.nan, dst_transform=dst_transform, dst_crs=target_crs,\n              dst_nodata=np.nan, resampling=Resampling.bilinear,\n              init_dest_nodata=True)","warp_nodata = -9999.0\n    source_for_warp = np.where(valid, data, warp_nodata).astype('float32')\n    display_filled = np.full((height,width), warp_nodata, dtype='float32')\n    reproject(source_for_warp, display_filled, src_transform=src_transform, src_crs=src.crs,\n              src_nodata=warp_nodata, dst_transform=dst_transform, dst_crs=target_crs,\n              dst_nodata=warp_nodata, resampling=Resampling.bilinear,\n              init_dest_nodata=True)\n    display = np.where(display_filled == warp_nodata, np.nan, display_filled)")
s=s.replace("context = county_all.to_crs(target_crs)","context_all = county_all[county_all['STATEFP'].astype(str).eq(str(selected.iloc[0]['STATEFP']))].to_crs(target_crs)\ncontext = context_all[context_all.geometry.intersects(county_utm.buffer(30000))]")
s=s.replace("ax.set_aspect('equal'); ax.grid(color='white', linewidth=.4, alpha=.45, zorder=2)","ax.set_xlim(xmin-12000, xmax+12000); ax.set_ylim(ymin-12000, ymax+12000)\nax.set_aspect('equal'); ax.grid(color='white', linewidth=.4, alpha=.45, zorder=2)")
# fix comment on context
open(p,'w').write(s)
print('patched')