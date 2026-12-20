import subprocess,os
r=subprocess.run(['grass','/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Hydrology/Question_04/Automated Specilized Agent/20261112T161549Z_b5050ed8/artifacts/workspace/grassdb/lancaster/PERMANENT','--exec','r.watershed','--help'],capture_output=True,text=True,timeout=60)
print((r.stdout+r.stderr)[:5000])