import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read().replace('return nearest_open_hospitals(load_tracts(tract_path), pd.read_csv(hospital_path))','return nearest_open_hospitals(load_tracts(tract_path), pd.read_csv(hospital_path, dtype={"hospital_id": "string"}))');open(p,'w').write(s)
p=os.environ['AGENT_WORKSPACE']+'/test_analysis.py'; s=open(p).read().replace('source_h = pd.read_csv(hospital_path)','source_h = pd.read_csv(hospital_path, dtype={"hospital_id": "string"})');open(p,'w').write(s)
# Update decision note to clarify IDs preserve strings
p=os.environ['AGENT_WORKSPACE']+'/decision_note.md'; s=open(p).read().replace('The CSV preserves GEOIDs, selected facility fields, tract internal-point coordinates, and distance in kilometres.','The CSV preserves GEOIDs and hospital IDs as text, selected facility fields, tract internal-point coordinates, and distance in kilometres.');open(p,'w').write(s)
