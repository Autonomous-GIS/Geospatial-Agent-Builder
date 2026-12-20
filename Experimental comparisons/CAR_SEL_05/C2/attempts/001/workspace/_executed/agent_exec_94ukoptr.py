import os,pandas as pd,json
w=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(os.path.join(w,'map_data.csv'))
print('rows',len(d),'unique geoid',d.GEOID.nunique(),'classes',d.choropleth_class.value_counts().sort_index().to_dict())
print('missing',d.isna().sum().to_dict(),'rate ranks match',set(d.area_density_rank)==set(range(1,16)),set(d.population_rate_rank)==set(range(1,16)))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['map.png','map_data.csv','decision_note.md','analysis.py']])
state=json.load(open(os.path.join(w,'skill_task_state.json')))
state['verified_evidence'] += ["Computed geodesic lengths: 197,570.84 included mapped road miles across Arizona; 211.63 miles in excluded classes.","All 15 counties joined with valid denominators; five quantile classes have three counties each; CSV has 15 unique GEOIDs and no missing values.","Alternative resident-normalized rates substantially reorder counties: Maricopa area rank 1/population-rate rank 15; Apache area rank 3/population-rate rank 1.","Rendered map visually inspected; all 15 counties and rank-linked exact-value table are legible."]
state['completed_operations']=["Inspected local input schemas and code distributions.","Computed geodesic line lengths and county area/population-normalized indicators.","Created five-class equal-count choropleth and accompanying exact-value/rank table.","Exported map_data.csv; wrote 274-word decision_note.md; produced reproducible analysis.py.","Validated county joins, values/ranks, class counts, outputs, and map layout."]
state['unresolved_assumptions'] += ["Selected road-associated MTFCC classes include vehicular trails, private/access, park-internal, and parking-lot roads; indicators depend on this operational definition."]
state['next_action']='Deliver artifacts; interpret as screening comparison only.'
json.dump(state,open(os.path.join(w,'skill_task_state.json'),'w'),indent=2)
print(d.head(3).to_string(index=False))