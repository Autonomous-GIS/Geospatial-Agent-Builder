import math,json,os
from pathlib import Path
P=76.2; CN=78; lam=.2
S=25400/CN-254
Ia=lam*S
Q=(P-Ia)**2/(P-Ia+S) if P>Ia else 0
area_km2=132.39
area_ac=32715.36
vol_m3=(Q/1000)*area_km2*1e6
vol_l=vol_m3*1000
vol_acft=vol_m3/1233.48183754752
area_mi2=area_km2/2.589988110336
print({'S_mm':S,'Ia_mm':Ia,'Q_mm':Q,'area_km2':area_km2,'area_acres':area_ac,'area_sqmi':area_mi2,'volume_m3':vol_m3,'volume_Mm3':vol_m3/1e6,'volume_acft':vol_acft,'runoff_acre_inches': Q/25.4*area_ac})
# Update task record
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'skill_task_state.json'; d=json.loads(f.read_text())
d['verified_evidence']=[{'source':'hydrology_storm_scenario.csv','verified_values':{'storm_id':'illustrative_2021_style_event','rainfall_mm':P,'curve_number':CN,'initial_abstraction_ratio':lam,'assumption':'Hypothetical screen; not fitted from SSURGO soils'}},{'source':'H02_regional.gpkg / H02_regional feature table','verified_values':{'objectid':20339,'name':'Headwaters Pequea Creek','huc12':'020503061201','states':'PA','areaacres':area_ac,'areasqkm':area_km2,'noncontributingareaacres':0,'source_description':'Watershed Boundary Dataset (WBD)','geometry_crs':'EPSG:4326'}}]
d['completed_operations'] += ['Identified target as HUC12 020503061201 (feature objectid 20339); used supplied WBD area fields.',f'Applied event CN equation with S={S:.5f} mm, Ia={Ia:.5f} mm, Q={Q:.6f} mm.',f'Computed runoff volume {vol_m3:.3f} m3 from Q depth times 132.39 km2 area.']
d['unresolved_assumptions']=['Area taken from WBD attributes (132.39 km2 / 32,715.36 acres); no reprojection-based independent area check performed because environment PROJ database is unavailable.','Storm rainfall is treated as spatially uniform and CN=78 and Ia/S=0.2 apply uniformly across the entire HUC12.','Event runoff equation estimates aggregate direct-runoff depth/volume only; no timing, routing, channel storage, or calibrated local parameters.']
d['next_action']='Report screening estimate with exact HUC12 geographic scope, equation, units, and non-event limitations; distinguish runoff volume from observed streamflow.'
f.write_text(json.dumps(d,indent=2))
