p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('hospitals = hospitals[(hospitals["state"] == "PA") & (hospitals["status"] == "OPEN")].copy()\nhospitals = hospitals.dropna(subset=["latitude", "longitude"])','hospitals = hospitals[(hospitals["state"] == "PA") & (hospitals["status"] == "OPEN")].copy()\nhospitals = hospitals.dropna(subset=["latitude", "longitude"])')
# it currently does use filtered var yes! assignment originally hospitals=hospitals[...] then hospital=hospitals.dropna good.
print(s[s.index('hospitals = pd.read_csv'):s.index('if hospitals.empty')])
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)