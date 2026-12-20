import os, subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('''_, _, dist_m = geod.inv(
    origin_lon[:, None], origin_lat[:, None],
    hosp_lon[None, :], hosp_lat[None, :]
)
nearest_m = np.min(dist_m, axis=1)''','''n_hosp = len(hosp_lon)
_, _, dist_m = geod.inv(
    np.repeat(origin_lon, n_hosp), np.repeat(origin_lat, n_hosp),
    np.tile(hosp_lon, len(origin_lon)), np.tile(hosp_lat, len(origin_lat))
)
nearest_m = dist_m.reshape(len(origin_lon), n_hosp).min(axis=1)''')
open(p,'w').write(s)
r=subprocess.run([sys.executable,p],capture_output=True,text=True,env=os.environ)
print('exit',r.returncode); print(r.stdout); print(r.stderr)
