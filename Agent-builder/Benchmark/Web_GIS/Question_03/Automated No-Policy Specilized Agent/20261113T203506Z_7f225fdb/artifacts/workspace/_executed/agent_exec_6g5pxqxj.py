from pathlib import Path
import os,json
out=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_map'
p=out/'server.py'; s=p.read_text(); s=s.replace("    def do_POST(self): self.send_error(405,'Read-only service: POST is not supported')", "    def guess_type(self,path):\n        if path.endswith('.geojson'): return 'application/geo+json'\n        return super().guess_type(path)\n    def do_POST(self): self.send_error(405,'Read-only service: POST is not supported')")
p.write_text(s)
st=out/'skill_task_state.json'; d=json.loads(st.read_text()); d['validation_gates']['api_and_browser_endpoints_smoke_test_pending']=False; d['completed_operations'].append('Smoke-tested local HTTP root and all three data endpoints (200); confirmed counts and POST rejection (405)'); d['next_action']='Ready to run locally; interactive basemap and Leaflet require browser internet access.'; st.write_text(json.dumps(d,indent=2))
print('patched MIME and task record')