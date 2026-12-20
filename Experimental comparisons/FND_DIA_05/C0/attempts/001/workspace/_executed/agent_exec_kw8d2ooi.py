import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');s=open(p).read(); old='''result["rank_shift_max_minus_typical"] = result["max_rank"] - result["typical_rank"]
result["typical_mean_pm25_ug_m3"] = result["typical_mean_pm25_ug_m3"].round(3)''';new='''result["rank_shift_max_minus_typical"] = result["max_rank"] - result["typical_rank"]
for col in ["typical_rank", "max_rank", "rank_shift_max_minus_typical", "max_site_num"]:
    result[col] = pd.to_numeric(result[col], errors="coerce").astype("Int64")
result["typical_mean_pm25_ug_m3"] = result["typical_mean_pm25_ug_m3"].round(3)'''
assert old in s;s=s.replace(old,new);open(p,'w').write(s)
import subprocess,sys
r=subprocess.run([sys.executable,p],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr)
print(open(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')).read().splitlines()[:4])