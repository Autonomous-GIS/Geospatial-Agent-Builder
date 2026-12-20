import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("std_elevation_m='std').reset_index()", "std_elevation_m=lambda x: x.std(ddof=0)).reset_index()")
s=s.replace("cmap=plt.get_cmap('terrain')\n    norm=plt.Normalize(vmin=float(np.percentile(z,1)),vmax=float(np.percentile(z,99)))", "cmap=plt.get_cmap('gist_earth')\n    norm=plt.Normalize(vmin=float(np.min(z)),vmax=float(np.max(z)))")
s=s.replace("the color scale clips display colors at the 1st/99th percentiles, without clipping the CSV or summary statistics.", "the color scale spans the full raster elevation range.")
open(p,'w').write(s)
print('updated', 'gist_earth' in s, 'ddof=0' in s)
