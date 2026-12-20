import os,json,csv,math
from pathlib import Path
from matplotlib import pyplot as plt
from matplotlib.patches import Polygon, Patch
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
features=json.loads((data/'areas.geojson').read_text())['features']
coverage={}
for f in features:
    p=f['properties']; denom=p['eligible_households']; num=p['connected_households']
    if num is None or denom is None or denom == 0:
        val=None
    else:
        val=100*num/denom
    coverage[p['area_id']]=val
# Save requested CSV: blank is deliberate missing/non-computable, with distinct causes described in brief.
with (ws/'coverage.csv').open('w',newline='') as out:
    w=csv.writer(out); w.writerow(['area_id','coverage_pct'])
    for f in features:
        aid=f['properties']['area_id']; val=coverage[aid]
        w.writerow([aid, '' if val is None else f'{val:.1f}'])

# Draw thematic map, preserving the supplied schematic polygon geography.
fig, ax=plt.subplots(figsize=(10,7.3),dpi=180)
fig.patch.set_facecolor('white'); ax.set_facecolor('white')
norm=Normalize(vmin=0,vmax=100); cmap=plt.get_cmap('cividis')
for f in features:
    p=f['properties']; aid=p['area_id']; coords=f['geometry']['coordinates'][0]
    val=coverage[aid]
    if aid=='D':
        face='#f4f4f4'; hatch='///'
    elif aid=='E':
        face='#f4f4f4'; hatch='xxx'
    else:
        face=cmap(norm(val)); hatch=None
    patch=Polygon(coords,closed=True,facecolor=face,edgecolor='#35404a',linewidth=1.6,hatch=hatch,zorder=2)
    ax.add_patch(patch)
    xs=[xy[0] for xy in coords[:-1]]; ys=[xy[1] for xy in coords[:-1]]
    x=sum(xs)/len(xs); y=sum(ys)/len(ys)
    ax.text(x,y+115,aid,ha='center',va='center',fontsize=15,fontweight='bold',color='#18232c',zorder=5)
    label=(f'{val:.0f}%' if val is not None else ('Undefined\n0 eligible' if aid=='D' else 'Unknown\ncount missing'))
    ax.text(x,y-105,label,ha='center',va='center',fontsize=11.2,color='#18232c',linespacing=1.2,zorder=5)
ax.set_xlim(-55,3055); ax.set_ylim(-50,2050); ax.set_aspect('equal'); ax.axis('off')
fig.suptitle('Household connection coverage',x=.5,y=.965,fontsize=20,fontweight='bold',color='#17232c')
fig.text(.5,.918,'Six synthetic zones  |  Connected households ÷ eligible households × 100',ha='center',fontsize=11.3,color='#45515b')
# Keep map panels separate from explanatory legend area.
fig.subplots_adjust(left=.08,right=.92,top=.87,bottom=.25)
sm=ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
cax=fig.add_axes([.20,.145,.60,.027])
cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[0,20,40,60,80,100])
cb.set_label('Coverage (%)',fontsize=10,labelpad=5); cb.ax.tick_params(labelsize=9,length=3)
handles=[Patch(facecolor='#f4f4f4',edgecolor='#35404a',hatch='///',label='Undefined — 0 eligible households'),
         Patch(facecolor='#f4f4f4',edgecolor='#35404a',hatch='xxx',label='Unknown — connected-household count missing')]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.035),ncol=2,frameon=False,fontsize=9.2,handlelength=2.2,columnspacing=2.2)
fig.text(.5,.008,'Schematic arrangement only; coordinates do not represent real locations or distances.',ha='center',fontsize=9,color='#58636b')
fig.savefig(ws/'coverage_map.png',dpi=180,bbox_inches='tight',facecolor='white')
plt.close(fig)

brief='''# Household connection coverage — cartographic brief

## What the map shows
Coverage is calculated per zone as **connected households ÷ eligible households × 100**. The six fictional zones and household counts are synthetic; the supplied geometry is a schematic arrangement, not real geography. No observation date is supplied. Percentages are: **A 30%, B 80%, C 0%, F 50%**. B is highest among computable zones; C has a valid zero (0 connected of 100 eligible).

## Missing and undefined values
The CSV leaves `coverage_pct` blank where a percentage cannot be calculated; a blank is **not zero**. D has 0 eligible households, so its denominator is zero and coverage is undefined even though its connected count is also zero. E has 100 eligible households but its connected-household count is missing (`null`), so coverage is unknown. The map uses separate hatch patterns and labels for these two cases; C's measured 0% is shown on the numeric color scale.

## Cartographic choices and limits
Polygons retain the supplied schematic grid and are filled with a sequential, perceptually ordered scale anchored to 0–100%. No-data states are patterned rather than assigned numeric colors. Equal-sized schematic polygons make zone comparison simple here, but the map does not show within-zone variation, real-world location, population distribution, or individual household risk. These synthetic values support only a comparison of the supplied zones; they should not be interpreted as real service coverage.

**Source:** supplied `areas.geojson` and accompanying `README.txt`. **Measure:** zone-level household percentage; counts are synthetic. **Outputs:** `coverage_map.png` and `coverage.csv`.
'''
(ws/'brief.md').write_text(brief)
# Persist compact task record as requested by cartography practice.
state={
 'objective':'Create a concise map and brief of household connection coverage for six supplied synthetic zones; save PNG, CSV, and Markdown in Workspace.',
 'definitions':{'coverage_pct':'100 * connected_households / eligible_households','zero_coverage':'valid computed value of 0 when connected count is zero and eligible denominator is positive','unknown_or_undefined':'not a numeric zero; missing connected count or zero denominator'},
 'selected_method':'Area-referenced polygon thematic map using a continuous sequential cividis scale fixed to 0–100%; distinct hatch treatments for zero-denominator and missing-count states.',
 'inputs':[{'path':'Data/areas.geojson','date':'not supplied','units':'six synthetic zones; household counts','provenance':'user-supplied local GeoJSON'}, {'path':'Data/README.txt','date':'not supplied','provenance':'user-supplied local description; states geometry schematic, counts synthetic, null means missing, zero denominator undefined'}],
 'verified_evidence':{'features':6,'areas':{k:coverage[k] for k in coverage},'source_properties_inspected':True,'geometry_and_crs_inspected':True},
 'artifacts':['coverage_map.png','coverage.csv','brief.md'],
 'completed_operations':['Computed zone-level percentage where denominator positive and connected count observed.','Preserved D (zero denominator) and E (missing connected count) as nonnumeric; distinguished both from C valid 0%.','Rendered map, exported CSV and brief.'],
 'unresolved_assumptions':['No observation date supplied.','Blank CSV values indicate not computable; brief and map identify the distinct reason for each blank area.'],
 'validation_gates':{'feature_count_and_join':'passed; all six source area_ids retained once','arithmetic':'passed; A=30, B=80, C=0, D undefined, E unknown, F=50','no_data_vs_zero':'passed; map styles and labels distinguish C from D and E','schematic_geography':'passed; no real-world coordinates, north arrow, or scale bar implied','visual_inspection':'pending'},
 'next_action':'Inspect rendered coverage_map.png, then complete visual validation and update task record.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('coverage',coverage)
print('files',[(x.name,x.stat().st_size) for x in [ws/'coverage_map.png',ws/'coverage.csv',ws/'brief.md',ws/'skill_task_state.json']])
print('csv:\n',(ws/'coverage.csv').read_text())