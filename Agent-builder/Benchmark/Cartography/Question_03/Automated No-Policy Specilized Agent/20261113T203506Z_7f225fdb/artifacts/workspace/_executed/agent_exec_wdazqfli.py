import os,json,fitz
w=os.environ['AGENT_WORKSPACE']; pdf=os.path.join(w,'brooklyn_older_adults_parks_brief.pdf'); doc=fitz.open(pdf)
assert len(doc)==2 and all(abs(pg.rect.width-792)<.1 and abs(pg.rect.height-612)<.1 for pg in doc)
texts=[pg.get_text() for pg in doc]
print('pages',len(doc),'bytes',os.path.getsize(pdf),'text lengths',[len(t) for t in texts])
print('validation strings', {s:any(s in t for t in texts) for s in ['Do not read as access','20–2024 ACS','public, open, usable recreation space','≥50%','4,000']})
p=os.path.join(w,'skill_task_state.json'); st=json.load(open(p)); st['completed_operations'] += ['Generated a two-page landscape-letter PDF with proportional circles and a park-property fraction choropleth; rendered and visually reviewed both pages and legends.','Validated final PDF has exactly two landscape-letter pages and checked embedded text for method/access caveats.']
st['verified_evidence']['final_artifacts']={'pdf':'Workspace/brooklyn_older_adults_parks_brief.pdf','page_previews':['Workspace/brief_page_1.png','Workspace/brief_page_2.png'],'page_count':len(doc),'page_size':'11 x 8.5 in landscape'}
st['next_action']='Complete; provide PDF link and concise summary of findings and interpretation limits.'
open(p,'w').write(json.dumps(st,indent=2))
