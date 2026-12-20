import requests, json
for ident in ['9nt8-h7nd','hm78-6dwm']:
 u=f'https://data.cityofnewyork.us/api/views/{ident}.json'
 try:
  r=requests.get(u,timeout=20)
  print(ident,r.status_code,r.url)
  if r.ok:
   d=r.json(); print('name=',d.get('name'),'description=',(d.get('description') or '')[:350], 'updated=', d.get('rowsUpdatedAt'))
 except Exception as e: print(ident,type(e).__name__,str(e)[:200])