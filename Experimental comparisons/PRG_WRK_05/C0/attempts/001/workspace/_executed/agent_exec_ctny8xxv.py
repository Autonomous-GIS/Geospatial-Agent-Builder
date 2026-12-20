import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read()
s=s.replace("h = h.dropna(subset=['latitude','longitude']).reset_index(drop=True)", "h = h.dropna(subset=['latitude','longitude'])\n    h = h[h.latitude.between(-90,90) & h.longitude.between(-180,180)].reset_index(drop=True)")
s=s.replace("geographic, filtering, threshold, and input/output checks.", "geographic, filtering, threshold, and data-integrity checks.")
open(p,'w').write(s)
p=os.environ['AGENT_WORKSPACE']+'/test_analysis.py'; s=open(p).read()
s=s.replace("'hospital_id':[1,2,3], 'name':['near closed','open east','open farther'],\n        'status':['CLOSED','OPEN','OPEN'], 'latitude':[0.0,0.0,1.0],\n        'longitude':[0.0,1.0,0.0]})", "'hospital_id':[1,2,3,4], 'name':['near closed','open east','open farther','invalid'],\n        'status':['CLOSED','OPEN','OPEN','OPEN'], 'latitude':[0.0,0.0,1.0,95.0],\n        'longitude':[0.0,1.0,0.0,0.0]})")
open(p,'w').write(s)
