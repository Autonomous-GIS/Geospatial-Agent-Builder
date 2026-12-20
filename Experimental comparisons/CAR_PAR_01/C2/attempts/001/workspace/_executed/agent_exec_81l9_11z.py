import pathlib,os,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for f in ['pima_terrain_map.png','parameter_comparison.png','cartography_notes.md','skill_task_state.json']:
 p=ws/f; print(f,p.exists(),p.stat().st_size)
