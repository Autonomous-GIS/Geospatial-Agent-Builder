from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""King County land-cover coverage audit; see decision_note.md for assumptions."""
from pathlib import Path
import os, csv
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.features import geometry_mask
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
DATA=Path(os.environ['AGENT_DATA_DIR']); OUT=Path(os.environ['AGENT_WORKSPACE'])
COUNTIES=DATA/'counties.geojson'; RASTER=DATA/'landcover_wa.tif'
CLASS_NAMES={11:'Open water',12:'Perennial ice/snow',21:'Developed, open space',22:'Developed, low intensity',23:'Developed, medium intensity',24:'Developed, high intensity',31:'Barren land',41:'Deciduous forest',42:'Evergreen forest',43:'Mixed forest',52:'Shrub/scrub',71:'Grassland/herbaceous',81:'Pasture/hay',82:'Cultivated crops',90:'Woody wetlands',95:'Emergent herbaceous wetlands'}
DEVELOPED={21,22,23,24}; WATER={11}
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    counties=gpd.read_file(COUNTIES)
    king=counties[(counties.NAME=='King') & (counties.STATEFP.astype(str).str.zfill(2)=='53')]
    if len(king)!=1 or king.iloc[0].GEOID!='53033': raise ValueError('Expected King County, WA, GEOID 53033')
    with rasterio.open(RASTER) as src:
        if src.count!=1 or src.crs is None: raise ValueError('Expected single-band raster with known CRS')
        geom=king.to_crs(src.crs).geometry.iloc[0]
        cropped,transform=mask(src,[geom],crop=True,filled=False,all_touched=False)
        data=cropped[0].data
        county_cells=geometry_mask([geom],out_shape=data.shape,transform=transform,invert=True,all_touched=False)
        valid=county_cells & ~np.ma.getmaskarray(cropped[0]); missing=county_cells & ~valid
        if np.any(valid & (data==src.nodata)): raise AssertionError('Declared nodata counted as valid')
        codes,nums=np.unique(data[valid],return_counts=True); counts={int(c):int(n) for c,n in zip(codes,nums)}
        county_n=int(county_cells.sum()); valid_n=int(valid.sum()); missing_n=int(missing.sum())
        if valid_n+missing_n!=county_n: raise AssertionError('Valid plus missing does not equal county support')
        unknown=set(counts)-set(CLASS_NAMES)
        if unknown: raise ValueError(f'Unmapped class codes {sorted(unknown)}')
        dev_n=sum(counts.get(c,0) for c in DEVELOPED); water_n=sum(counts.get(c,0) for c in WATER)
        other_n=valid_n-dev_n-water_n; nonwater_n=valid_n-water_n
        if dev_n+water_n+other_n!=valid_n: raise AssertionError('Land cover groups do not sum to valid cells')
        cell_km2=abs(src.transform.a*src.transform.e-src.transform.b*src.transform.d)/1e6
        if not np.isclose(cell_km2,0.0009): raise ValueError(f'Expected 30m cells, got {cell_km2} km2')
        pct=lambda n,d: 100*n/d if d else ''
        area=lambda n: n*cell_km2
        fields=['record_level','category','class_code','class_name','cell_count','area_km2_est','pct_county_grid','pct_all_valid','pct_nonwater_valid','all_valid_denominator_cells','nonwater_valid_denominator_cells','notes']
        rows=[]
        for cat,n in [('Developed',dev_n),('Water',water_n),('Other land cover',other_n),('Missing coverage',missing_n)]:
            rows.append(dict(record_level='category',category=cat,class_code='',class_name='',cell_count=n,area_km2_est=area(n),pct_county_grid=pct(n,county_n),pct_all_valid=pct(n,valid_n) if cat!='Missing coverage' else '',pct_nonwater_valid=pct(n,nonwater_n) if cat not in ('Water','Missing coverage') else '',all_valid_denominator_cells=valid_n,nonwater_valid_denominator_cells=nonwater_n,notes=''))
        rows.append(dict(record_level='developed_share',category='Developed land share',class_code='',class_name='codes 21-24',cell_count=dev_n,area_km2_est=area(dev_n),pct_county_grid='',pct_all_valid=pct(dev_n,valid_n),pct_nonwater_valid=pct(dev_n,nonwater_n),all_valid_denominator_cells=valid_n,nonwater_valid_denominator_cells=nonwater_n,notes='Requested comparison; water code 11 excluded from nonwater denominator.'))
        for code,name in sorted(CLASS_NAMES.items()):
            n=counts.get(code,0); cat='Developed' if code in DEVELOPED else 'Water' if code in WATER else 'Other land cover'
            rows.append(dict(record_level='landcover_class',category=cat,class_code=code,class_name=name,cell_count=n,area_km2_est=area(n),pct_county_grid=pct(n,county_n),pct_all_valid=pct(n,valid_n),pct_nonwater_valid='' if code in WATER else pct(n,nonwater_n),all_valid_denominator_cells=valid_n,nonwater_valid_denominator_cells=nonwater_n,notes=''))
        rows.append(dict(record_level='total',category='County rasterized support',class_code='',class_name='Valid + missing',cell_count=county_n,area_km2_est=area(county_n),pct_county_grid=100.0,pct_all_valid='',pct_nonwater_valid='',all_valid_denominator_cells=valid_n,nonwater_valid_denominator_cells=nonwater_n,notes='30 m cell centers inside county boundary.'))
        with open(OUT/'coverage_audit.csv','w',newline='',encoding='utf-8') as f:
            wr=csv.DictWriter(f,fieldnames=fields); wr.writeheader(); wr.writerows(rows)
        cat=np.full(data.shape,-1,dtype=np.int8)
        cat[county_cells & missing]=3; cat[county_cells & valid]=2
        cat[county_cells & valid & np.isin(data,list(WATER))]=1
        cat[county_cells & valid & np.isin(data,list(DEVELOPED))]=0
        display=np.ma.masked_less(cat,0); colors=['#d73027','#3182bd','#86b879','#bdbdbd']
        cmap=ListedColormap(colors); cmap.set_bad((1,1,1,0)); norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],cmap.N)
        fig,ax=plt.subplots(figsize=(9,8),constrained_layout=True)
        extent=(transform.c,transform.c+data.shape[1]*transform.a,transform.f+data.shape[0]*transform.e,transform.f)
        ax.imshow(display,extent=extent,origin='upper',interpolation='nearest',cmap=cmap,norm=norm)
        king.boundary.plot(ax=ax,color='#222222',linewidth=.8); ax.set_aspect('equal'); ax.set_axis_off()
        ax.set_title('King County, Washington — land-cover and raster coverage\n30 m cell-center support')
        labels=['Developed (21–24)','Water (11)','Other valid land cover','Missing raster coverage']
        ax.legend([Patch(facecolor=colors[i],edgecolor='none',label=x) for i,x in enumerate(labels)],loc='lower left',frameon=True,fontsize=9)
        fig.savefig(OUT/'coverage_map.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)
    dev_all=pct(dev_n,valid_n); dev_nonwater=pct(dev_n,nonwater_n)
    note=f"""# King County land-cover coverage audit

## Result

On a 30 m grid using pixel centers within King County (GEOID 53033), the rasterized county support is **{county_n:,} cells** ({area(county_n):,.3f} km² estimated). **{valid_n:,} cells ({pct(valid_n,county_n):.3f}%)** have valid mapped classes; **{missing_n:,} ({pct(missing_n,county_n):.3f}%)** are missing coverage. Among valid cells, developed land (codes 21–24) covers **{dev_n:,} cells ({dev_all:.3f}% of all valid coverage)**. Excluding open water (code 11), the nonwater-valid denominator is **{nonwater_n:,} cells**, and developed land is **{dev_nonwater:.3f}%**. Water accounts for **{water_n:,} cells ({pct(water_n,county_n):.3f}% of county grid support; {pct(water_n,valid_n):.3f}% of valid coverage)**. Remaining valid codes are grouped as other land cover.

## Method and interpretation

County membership uses raster cell centers (not fractional boundary-cell intersections); each 30 m EPSG:5070 cell is treated as 900 m². Valid cells are separated from declared nodata (0). This is descriptive mapped coverage, not thematic accuracy.

The raster has no embedded class legend/version/date. Codes are interpreted using a familiar NLCD crosswalk: developed 21–24 and open water 11. Code 12 (perennial ice/snow) is grouped under other, not water. Confirm the source product legend before relying on these semantics. The all-valid percentage includes water in its denominator; nonwater-valid excludes only code 11 and excludes missing cells. It is observed valid land, not all county land area.

## Recommended use

No task-specific acceptance threshold was supplied, so no pass/fail fitness judgment is made. Verify product vintage, authoritative legend, and any required boundary-area method for the intended application. See `coverage_audit.csv` for class counts, estimated areas, and denominators; `coverage_map.png` maps the four requested groups.
"""
    (OUT/'decision_note.md').write_text(note,encoding='utf-8')
    print(f'county={county_n}; valid={valid_n}; missing={missing_n}; developed={dev_n}; water={water_n}; other={other_n}; dev_pct_valid={dev_all:.6f}; dev_pct_nonwater={dev_nonwater:.6f}')
if __name__=='__main__': main()
'''
(w/'analysis.py').write_text(script,encoding='utf-8')
print('wrote',w/'analysis.py')