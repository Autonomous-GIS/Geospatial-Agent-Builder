import requests
for url in ['https://data.cityofnewyork.us/resource/9nt8-h7nd.json?$limit=1','https://data.cityofnewyork.us/resource/hm78-6dwm.json?$limit=1','https://api.census.gov/data/2024/acs/acs5?get=NAME,B01001_001E&for=county:047&in=state:36']:
 try:
  r=requests.get(url,timeout=30); print(r.status_code,r.url, r.text[:600])
 except Exception as e: print(type(e).__name__,e)