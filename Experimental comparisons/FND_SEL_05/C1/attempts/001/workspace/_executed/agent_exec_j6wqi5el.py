import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('if (base.total_population_est <= 0).any():\n    raise ValueError("Population denominator must be positive")','if (base.total_population_est < 0).any():\n    raise ValueError("Negative population denominator found")\n# Zero-population tracts remain in output; per-capita rates are undefined there.').replace('out[f"known_beds_per_10000_{r}km"] = sums / out.total_population_est.to_numpy() * 10000','pop = out.total_population_est.to_numpy(dtype=float)\n    out[f"known_beds_per_10000_{r}km"] = np.divide(sums * 10000, pop, out=np.full(len(pop), np.nan), where=pop > 0)').replace('eligible = (out.open_hospitals_10km > 0) & (out.facilities_with_beds_10km > 0)','eligible = ((out.open_hospitals_10km > 0) & (out.facilities_with_beds_10km > 0) &\n            (out.total_population_est > 0))')
open(p,'w').write(s)
import subprocess,sys
p2=subprocess.run([sys.executable,p],capture_output=True,text=True,cwd=os.environ['AGENT_WORKSPACE'])
print('rc',p2.returncode,p2.stdout,p2.stderr[:1000])