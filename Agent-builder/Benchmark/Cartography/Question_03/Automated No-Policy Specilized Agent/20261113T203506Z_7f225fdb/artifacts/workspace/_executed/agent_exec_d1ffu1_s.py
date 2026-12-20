import fitz,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_older_adults_parks_brief.pdf'); d=fitz.open(p); words=d[0].get_text('words')
for w in words:
 if '%' in w[4] or w[4].replace(',','').isdigit(): print(w[:5])