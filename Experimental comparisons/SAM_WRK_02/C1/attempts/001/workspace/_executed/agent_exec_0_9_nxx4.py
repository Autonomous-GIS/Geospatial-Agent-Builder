import os,csv
p=os.environ['AGENT_WORKSPACE']
for n in ['king_terrain_cover.csv','geographic_summary.md','methods.md']:
 f=os.path.join(p,n); print(n,os.path.getsize(f),os.path.isfile(f))
with open(os.path.join(p,'king_terrain_cover.csv')) as f:
 r=list(csv.DictReader(f)); print('rows',len(r),'fields',list(r[0]),'county rows',[(x['cover_group'],x['pixel_count'],x['mean_slope_deg'],x['median_slope_deg']) for x in r if x['geographic_area']=='King County'])