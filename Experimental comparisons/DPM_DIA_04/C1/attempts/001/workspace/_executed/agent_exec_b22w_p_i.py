import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p,encoding='utf8').read()
# Remove odd zero-width-character hacks in literal labels.
s=s.replace('missing_or_blank_LINE​ARID".replace("\\u200b", "")','missing_or_blank_LINEARID')
s=s.replace('duplicate_LINE​ARID".replace("\\u200b", "")','duplicate_LINEARID')
old='''example = collision.sort_values(["geometry_group", "LINEARID"]).head(4)
examples = "; ".join(f"{r.LINEARID} ({r.FULLNAME or '[blank]'})" for r in example.itertuples())'''
new='''example = collision.sort_values(["geometry_group", "LINEARID"]).groupby("geometry_group", sort=False).head(2)
def shown_name(value):
    return "[blank]" if pd.isna(value) or str(value).strip() == "" else str(value)
examples = "; ".join(
    " / ".join(f"{r.LINEARID} ({shown_name(r.FULLNAME)})" for r in group.itertuples())
    for _, group in example.groupby("geometry_group", sort=False)
)'''
assert old in s
s=s.replace(old,new)
open(p,'w',encoding='utf8').write(s)
print('updated', '\u200b' in s)
