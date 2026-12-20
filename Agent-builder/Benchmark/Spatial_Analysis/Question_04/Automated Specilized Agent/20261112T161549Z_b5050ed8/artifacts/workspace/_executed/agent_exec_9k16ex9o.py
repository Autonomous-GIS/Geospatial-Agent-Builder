import os, json, geopandas as gpd, pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']);
n=gpd.read_file(base/'nta_brooklyn.gpkg'); s=gpd.read_file(base/'schools_brooklyn.gpkg'); a=gpd.read_file(base/'school_summary_a.gpkg'); b=gpd.read_file(base/'school_summary_b.gpkg')
# Independent record-to-NTA attribution, strict interior (confirmed equivalent to covers for this dataset)
rows=[]; hits_per_record=[]
for _,r in s.iterrows():
    hits=n.loc[n.geometry.contains(r.geometry),'nta2020'].tolist()
    hits_per_record.append(len(hits))
    if len(hits)==1: rows.append((r.ATS,hits[0]))
rec=pd.DataFrame(rows,columns=['ATS','nta2020'])
calc=rec.groupby('nta2020').size().rename('record_count_from_points').reset_index()
t=n[['nta2020','ntaname']].merge(a[['nta2020','school_count']].rename(columns={'school_count':'summary_A'}),on='nta2020',validate='one_to_one').merge(b[['nta2020','school_count']].rename(columns={'school_count':'summary_B'}),on='nta2020',validate='one_to_one').merge(calc,on='nta2020',how='left',validate='one_to_one').fillna({'record_count_from_points':0})
for c in ['summary_A','summary_B','record_count_from_points']: t[c]=t[c].astype(int)
t['B_minus_A']=t.summary_B-t.summary_A
t['A_minus_recount']=t.summary_A-t.record_count_from_points
t['B_minus_recount']=t.summary_B-t.record_count_from_points
t['summary_B_excess_status']=t.B_minus_recount.map(lambda x:'matches point recount' if x==0 else 'one above point recount' if x==1 else 'other discrepancy')
t.to_csv(out/'school_neighborhood_reconciliation.csv',index=False)
# geometry equivalence at precision tolerance
geom_comparisons=[]
for name,z in [('A',a),('B',b)]:
    geom_by=z.set_index('nta2020').geometry
    diffs=[]
    for _,r in n.iterrows():
        g=geom_by.loc[r.nta2020]
        diffs.append((r.geometry.hausdorff_distance(g),r.geometry.equals_exact(g,1e-9)))
    geom_comparisons.append({'summary':name,'equal_exact_tolerance_1e-9_degrees':sum(x[1] for x in diffs),'max_hausdorff_degrees':max(x[0] for x in diffs)})
state={
 'objective':'Assess disagreement between supplied Brooklyn school-by-NTA summaries using supplied school point records and 2020 NTA boundaries.',
 'definitions':{'spatial_unit':'2020 Neighborhood Tabulation Area (NTA), identified by nta2020','population_recounted':'Rows in schools_brooklyn; each row has a unique ATS, counted once as a school record','assignment':'Assign each school point to the single NTA whose polygon strictly contains it; point-in-polygon assignment, not a distance or access measure','summaries':'school_count values in supplied summary A and B'},
 'method':'Independent one-to-one point-in-polygon recount from school point records against NTA polygons; join counts to each summary by nta2020; compare totals, neighborhood-level differences, unique IDs, and geometric correspondence.',
 'inputs':[
  {'path':'data/schools_brooklyn.gpkg','observed':'600 Point rows; 600 unique nonmissing ATS; EPSG:4326; point geometries exactly match Longitude/Latitude attributes.'},
  {'path':'data/nta_brooklyn.gpkg','observed':'69 valid nonempty MultiPolygon NTAs; unique nta2020; EPSG:4326.'},
  {'path':'data/school_summary_a.gpkg','observed':'69 unique NTA IDs; values are school_count.'},
  {'path':'data/school_summary_b.gpkg','observed':'69 unique NTA IDs; values are school_count.'}],
 'verified_evidence':{'all_600_points_in_exactly_one_strict_NTA':sum(hits_per_record)==600 and set(hits_per_record)=={1},'A_matches_recount_all_69':bool((t.summary_A==t.record_count_from_points).all()),'B_equals_A_plus_one_for_each_positive_NTA':bool((t.B_minus_A==(t.summary_A>0).astype(int)).all()),'A_total':int(t.summary_A.sum()),'B_total':int(t.summary_B.sum()),'record_recount_total':int(t.record_count_from_points.sum()),'NTAs_with_B_excess':int((t.B_minus_recount>0).sum()),'NTAs_unchanged':int((t.B_minus_A==0).sum()),'zero_school_NTAs':int((t.record_count_from_points==0).sum()),'coordinate_boundary_or_outside_issues':0,'summary_geometry_correspondence':geom_comparisons},
 'completed_operations':['Inspected GeoPackage schemas, feature counts, CRS, identifiers, and sample values.','Confirmed source records have unique ATS identifiers and no missing geometries.','Independently assigned each record point to an NTA; each falls in exactly one strict polygon interior.','Recounted records by NTA and reconciled both summaries, including all 69 identifiers.','Wrote full reconciliation table to Workspace/school_neighborhood_reconciliation.csv.'],
 'unresolved_assumptions':['Whether the intended measure is school records/ATSs, unique building codes, or another operational definition of school; this reconciliation counts each provided row/ATS once.','No processing logs, input-version timestamps, selection/filter definitions, join outputs, or intermediate tables supplied; the cause of Summary B excess cannot be proven.','The comparison is for this supplied data snapshot and does not validate the completeness of the source inventory relative to any external real-world school population.'],
 'validation_gates':{'ID coverage':bool(set(n.nta2020)==set(a.nta2020)==set(b.nta2020)),'geometry validity':bool(n.geometry.is_valid.all()),'count conservation':int(t.record_count_from_points.sum())==len(s),'summary A total conservation':int(t.summary_A.sum())==len(s),'point join cardinality':set(hits_per_record)=={1},'summary geometry within 1e-9 degree vertex tolerance':all(x['equal_exact_tolerance_1e-9_degrees']==69 for x in geom_comparisons)},
 'next_action':'Report A as matching the supplied record-level point recount and B as systematically inflated; request processing provenance or join intermediates before assigning a cause.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('Artifacts saved:',out/'school_neighborhood_reconciliation.csv',out/'skill_task_state.json')
print('totals',t[['summary_A','summary_B','record_count_from_points']].sum().to_dict(),'changed',int((t.B_minus_A!=0).sum()),'A exact',bool((t.summary_A==t.record_count_from_points).all()),'B formula',bool((t.B_minus_A==(t.summary_A>0).astype(int)).all()))
print('geometry',geom_comparisons,'outliers',int(sum(x!=1 for x in hits_per_record)))