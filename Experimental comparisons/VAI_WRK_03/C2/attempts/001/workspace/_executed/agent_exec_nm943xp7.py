import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read()
s=s.replace('Method: the supplied hospital file was filtered to Pennsylvania and assigned to the county polygon containing its longitude/latitude point (GeoJSON WGS84; `covers`).', 'Method: the supplied hospital file was filtered to Pennsylvania and assigned to the county polygon covering its longitude/latitude point (`covers`). GeoJSON is standard WGS84; hospital coordinates have no CRS metadata, so their compatibility with WGS84 is an assumption.')
open(p,'w').write(s)
