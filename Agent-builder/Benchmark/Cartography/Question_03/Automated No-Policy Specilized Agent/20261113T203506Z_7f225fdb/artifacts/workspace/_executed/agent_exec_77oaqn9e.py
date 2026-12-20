import os,json,fitz
w=os.environ['AGENT_WORKSPACE']; f=os.path.join(w,'brooklyn_older_adults_parks_brief.pdf'); d=fitz.open(f)
assert len(d)==2 and all(abs(pg.rect.width-792)<.1 and abs(pg.rect.height-612)<.1 for pg in d)
text='\n'.join(pg.get_text() for pg in d)
assert all(k in text for k in ['Do not read as access','not independently confirmed accessible park space','Spring Creek','4,000','≥50%'])
statep=os.path.join(w,'skill_task_state.json'); st=json.load(open(statep)); st['completed_operations'].append('Final validation: proportional circle areas use a common zero-based area scale (zero has a separate open marker); percentage class labels and both pages visually reviewed; PDF verified as two 11 × 8.5 in pages.')
st['verified_evidence']['final_artifacts']={'pdf':'Workspace/brooklyn_older_adults_parks_brief.pdf','page_previews':['Workspace/brief_page_1.png','Workspace/brief_page_2.png'],'page_count':2,'page_size':'11 x 8.5 in landscape','file_size_bytes':os.path.getsize(f)}
st['next_action']='Complete; provide the brief link and a concise summary with access limitations.'
open(statep,'w').write(json.dumps(st,indent=2))
print(os.path.getsize(f),len(text))