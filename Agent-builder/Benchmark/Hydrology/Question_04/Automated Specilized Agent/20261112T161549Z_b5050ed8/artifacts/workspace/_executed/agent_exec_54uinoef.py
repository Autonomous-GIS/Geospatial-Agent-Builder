import requests,os
url='https://waterservices.usgs.gov/nwis/site/?format=rdb&sites=01576500&siteOutput=expanded&siteStatus=all'
try:
 r=requests.get(url,timeout=30); print('status',r.status_code,'bytes',len(r.content),'url',r.url,'ctype',r.headers.get('content-type'))
 print(r.text[:3000])
 if r.ok: open(os.environ['AGENT_WORKSPACE']+'/usgs_nwis_site_01576500.rdb','wb').write(r.content)
except Exception as e: print(type(e).__name__,str(e))