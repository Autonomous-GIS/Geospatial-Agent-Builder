import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']; c=pd.read_csv(os.path.join(w,'import_checks.csv'))
c.loc[c.check.eq('points_outside_reported_county'),'details']='2 points not covered by polygon matching reported FIPS; retained as supplied without coordinate edits. Exceptions: hospital_id 177585542 (Gila, -110.417876, 33.295758); 7885739 (Pima, -110.887300, 32.516775).'
c.loc[c.check.eq('name_field_distinct_values'),'details']='Source name field is retained unchanged; all Arizona rows contain the literal value "Arizona", which is not a usable facility name.'
c.to_csv(os.path.join(w,'import_checks.csv'),index=False)
print(open(os.path.join(w,'import_checks.csv')).read()[-1000:])