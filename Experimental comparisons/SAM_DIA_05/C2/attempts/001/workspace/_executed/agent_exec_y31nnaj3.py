import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read()
anchor="df=pd.DataFrame(records)\n# Diagnostic ranks and transparent robust distribution flags; flags are prompts,\n"
insert="""df=pd.DataFrame(records)
# Projection sensitivity against CONUS Albers equal-area. Recompute intersections
# from identically sourced features so both length and polygon area use the alternate CRS.
alt_tracts=tracts.to_crs('EPSG:5070').reset_index(drop=True)
alt_roads=roads.to_crs('EPSG:5070')
alt_sidx=alt_roads.sindex
alt_density=[]
for _,t_alt in alt_tracts.iterrows():
    ii=alt_sidx.query(t_alt.geometry,predicate='intersects')
    length=sum(alt_roads.geometry.iloc[i].intersection(t_alt.geometry).length for i in ii)
    alt_density.append({'GEOID':t_alt.GEOID,'density_EPSG5070_sensitivity':length*1000/t_alt.geometry.area if t_alt.geometry.area else np.nan})
df=df.merge(pd.DataFrame(alt_density),on='GEOID',how='left',validate='one_to_one')
df['EPSG5070_density_change_pct']=(df.density_EPSG5070_sensitivity/df.clipped_density_km_per_km2-1)*100
# Diagnostic ranks and transparent robust distribution flags; flags are prompts,
"""
assert anchor in s
s=s.replace(anchor,insert)
s=s.replace(" 'clipped_density':{'median':float(df.clipped_density_km_per_km2.median()),", " 'projection_sensitivity':{'max_abs_change_pct':float(df.EPSG5070_density_change_pct.abs().max()),'median_abs_change_pct':float(df.EPSG5070_density_change_pct.abs().median()),'epsg5070_top5':df.nlargest(5,'density_EPSG5070_sensitivity')[['GEOID','density_EPSG5070_sensitivity']].to_dict('records')},\n 'clipped_density':{'median':float(df.clipped_density_km_per_km2.median()),")
open(p,'w').write(s)
print('patched')