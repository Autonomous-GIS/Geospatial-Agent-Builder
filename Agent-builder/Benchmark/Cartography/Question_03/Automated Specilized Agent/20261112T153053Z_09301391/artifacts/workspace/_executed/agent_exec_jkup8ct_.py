import os, json, subprocess, glob
ws=os.environ['AGENT_WORKSPACE']; pdf=os.path.join(ws,'brooklyn_older_adults_park_property_brief.pdf')
print('pdf exists/size',os.path.exists(pdf),os.path.getsize(pdf))
for cmd in [['pdfinfo',pdf],['pdftotext',pdf,'-']]:
 try:
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=20)
  print('\nCMD',cmd[0],'exit',r.returncode)
  print((r.stdout[:1700] if cmd[0]=='pdfinfo' else r.stdout[:2400]))
 except Exception as e: print(cmd[0],repr(e))
statep=os.path.join(ws,'skill_task_state.json'); s=json.load(open(statep))
s['completed_operations'] += ['Produced a two-page landscape PDF brief, paired NTA choropleths, page PNG proofs and reproducible build script.','Inspected page-one and page-two renders; corrected the page-one summary callout overlap and rechecked final page one.']
s['verified_evidence'] += ['Visual QA confirms legends separate count zero from no-estimate and park zero from positive property-share classes; page two states the inference limits and missingness.']
s['verified_artifacts']={
 'pdf':'brooklyn_older_adults_park_property_brief.pdf',
 'page_previews':['brooklyn_brief_page1.png','brooklyn_brief_page2.png'],
 'map_images':['brooklyn_older_adult_count_map.png','brooklyn_park_property_share_map.png'],
 'reproducible_build_script':'build_brooklyn_brief.py'
}
s['next_action']='Delivered; retain the explicit limits that the maps are exploratory NTA patterns and do not measure recreation access.'
with open(statep,'w') as f: json.dump(s,f,indent=2)
print('state updated',statep)