import json, os, csv
P=76.2
CN=78
lam=0.2
S=25400/CN-254
Ia=lam*S
Q=(P-Ia)**2/(P-Ia+S) if P>Ia else 0
area_km2=132.39
area_m2=area_km2*1e6
vol_m3=Q/1000*area_m2
vol_Mm3=vol_m3/1e6
vol_acft=vol_m3/1233.48183754752
print({'S_mm':S,'Ia_mm':Ia,'runoff_depth_mm':Q,'area_km2':area_km2,'volume_m3':vol_m3,'volume_Mm3':vol_Mm3,'acre_feet':vol_acft})
root=os.environ['AGENT_WORKSPACE']
state={'objective':'Estimate total direct runoff volume for Headwaters Pequea Creek HUC12 under supplied hypothetical storm scenario.','definitions':{'geographic_unit':'HUC12 020503061201, Headwaters Pequea Creek','runoff_construct':'event direct-runoff depth from NRCS curve-number equation multiplied by HUC12 area; not discharge or observed event runoff','scenario':{'storm_rainfall_mm':P,'curve_number':CN,'initial_abstraction_ratio':lam,'assumption':'Hypothetical screen; not fitted from SSURGO soils'}},'selected_method':'Lumped NRCS SCS-CN event runoff: S=25400/CN-254 (mm); Ia=lambda*S; Q=(P-Ia)^2/(P-Ia+S) when P>Ia; volume=Q*area. Uniform rainfall and CN assumed across unit.','required_inputs':[{'name':'storm rainfall','value':P,'unit':'mm','provenance':'data/hydrology_storm_scenario.csv','date_support':'hypothetical event; no duration/date specified'},{'name':'curve number','value':CN,'unit':'dimensionless','provenance':'data/hydrology_storm_scenario.csv; not locally fitted'},{'name':'initial abstraction ratio','value':lam,'unit':'dimensionless','provenance':'data/hydrology_storm_scenario.csv'},{'name':'HUC12 area','value':area_km2,'unit':'km2','provenance':'H02_regional.gpkg attribute areasqkm; feature HUC12 020503061201'}],'verified_evidence':['Matched feature name Headwaters Pequea Creek and HUC12 020503061201 in H02_regional.gpkg; stated area 132.39 km2 (32,715.36 acres).','Scenario CSV row inspected: 76.2 mm rainfall, CN 78, Ia/S 0.2; explicitly hypothetical, not SSURGO-fitted.'],'completed_operations':{'potential_retention_S_mm':S,'initial_abstraction_Ia_mm':Ia,'runoff_depth_mm':Q,'runoff_volume_m3':vol_m3,'runoff_volume_Mm3':vol_Mm3,'runoff_volume_acre_feet':vol_acft},'unresolved_assumptions':['Uniform storm depth and CN over HUC12','CN applicability and antecedent moisture/land cover/soil conditions are not established','No event duration, hyetograph, routing, storage, infiltration dynamics, or observed flow supplied','HUC12 mapped boundary is reporting/topographic unit, not independently verified event-contributing boundary'],'validation_gates':{'input_readback':'passed','formula_and_units':'to validate','spatial scope match':'passed by HUC12 name/code and area field','independent hydrologic validation':'unavailable; screening estimate only'},'next_action':'Verify calculations and report volume with limitations.'}
with open(os.path.join(root,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
