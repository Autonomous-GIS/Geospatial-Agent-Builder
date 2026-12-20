import geopandas as gpd, os, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(D,'school_summary_b.gpkg')); n=gpd.read_file(os.path.join(D,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(D,'schools_brooklyn.gpkg'))
# per-NTA geometry exact identity
ag=a.set_index('nta2020').geometry; ng=n.set_index('nta2020').geometry; bg=b.set_index('nta2020').geometry
print('geometry equal per key A/N',sum(ag.loc[k].equals(ng.loc[k]) for k in ag.index),'B/N',sum(bg.loc[k].equals(ng.loc[k]) for k in bg.index),'of',len(n))
# canonical point counts within
j=gpd.sjoin(s,n[['nta2020','ntaname','geometry']],how='left',predicate='within')
c=j.groupby('nta2020').size().rename('recount').reset_index()
z=n[['nta2020','ntaname']].merge(c,on='nta2020',how='left').merge(a[['nta2020','school_count']].rename(columns={'school_count':'A'}),on='nta2020').merge(b[['nta2020','school_count']].rename(columns={'school_count':'B'}),on='nta2020')
z['B_minus_A']=z.B-z.A; z['recount_minus_A']=z.recount-z.A
z.to_csv(os.path.join(W,'school_neighborhood_comparison.csv'),index=False)
print('A exact',z.recount_minus_A.eq(0).all(),'B delta counts',z.B_minus_A.value_counts().to_dict(),'sum recount',z.recount.sum(),'sumA',z.A.sum(),'sumB',z.B.sum())
print('B discrepancy by neighborhood',z.loc[z.B_minus_A.ne(0),['nta2020','ntaname','recount','A','B','B_minus_A']].to_dict('records'))
print('matches keys',set(a.nta2020)==set(b.nta2020)==set(n.nta2020),'unique all',a.nta2020.is_unique,b.nta2020.is_unique,n.nta2020.is_unique)
# task state
p=os.path.join(W,'skill_task_state.json'); st=json.load(open(p)); st['operations_completed']=['Inspected all four GeoPackages: 600 school points, 69 Brooklyn NTA polygons, and two 69-row summaries; all layers EPSG:4326.','Verified unique/non-null ATS IDs; school point geometries agree with Longitude/Latitude to floating precision; all school points match exactly one NTA under both within and intersects.','Recounted schools by NTA using point-within-polygon; independently reproduced summary A exactly across all 69 NTAs (total 600).','Compared summaries: B exceeds A by exactly 1 in 56 NTAs, is equal in 13, and totals 656 versus 600; comparison CSV saved.','Checked boundary geometries by NTA key: summary A and supplied boundaries have exact topological equality in all 69 features.' ]
st['unresolved_assumptions']=['No processing scripts, join settings, duplicate handling, source/processing dates, or provenance for either summary were supplied; cannot establish why B adds 56 counts or whether intended counting rule differed.','Point-in-polygon count assumes one supplied school record represents one countable school and each point is assigned once; supplied ATS identifiers are unique.']
st['validation_gates']=['69 unique NTA keys in each layer; matching key sets.','All 600 point records assigned to exactly one polygon; within and intersects result totals coincide, so no exact boundary points affect counts.','A reconciles exactly to point recount; B does not. Geometries checked as above.']
st['next_action']='Report defensible numerical reconciliation and distinguish unverified explanations for B.'
json.dump(st,open(p,'w'),indent=2)
print('saved csv and state')