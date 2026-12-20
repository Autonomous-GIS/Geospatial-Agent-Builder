from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR']); W.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Create a tract-level Pima County, Arizona map of estimated residents below poverty.
Inputs: tracts_az.gpkg and acs_az.csv in AGENT_DATA_DIR (or --data-dir).
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE (or --out-dir).
"""
from pathlib import Path
import argparse, os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

# Explicit break design: separate zero (no estimated residents) from positive totals;
# positive boundaries are rounded around observed quintile cutpoints, but counts are
# shown as counts. The bins are descriptive rank groupings, not policy thresholds.
CLASS_EDGES = [0, 150, 300, 520, 875, np.inf]
CLASS_LABELS = ["0", "1–150", "151–300", "301–520", "521–875", "876+"]
COLORS = ["#fff7ec", "#fee8c8", "#fdd49e", "#fc8d59", "#e34a33", "#990000"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR', str(Path(__file__).resolve().parent.parent / 'input')))
    parser.add_argument('--out-dir', default=os.environ.get('AGENT_WORKSPACE', str(Path(__file__).resolve().parent)))
    args = parser.parse_args()
    data_dir, out_dir = Path(args.data_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    boundaries_path, table_path = data_dir/'tracts_az.gpkg', data_dir/'acs_az.csv'
    areas = gpd.read_file(boundaries_path)
    table = pd.read_csv(table_path, dtype={'GEOID':'string'})

    key = 'GEOID'
    if areas[key].isna().any() or table[key].isna().any():
        raise ValueError('Missing tract GEOID')
    if not areas[key].is_unique or not table[key].is_unique:
        raise ValueError('Expected one polygon and one estimate row per tract')
    if areas.crs is None:
        raise ValueError('Boundary CRS is missing')
    count_col = 'below_poverty_est'
    for c in ['below_poverty_est', 'poverty_universe_est', 'total_population_est']:
        table[c] = pd.to_numeric(table[c], errors='raise')
    counts = table[count_col].dropna()
    if (counts < 0).any() or not np.isfinite(counts).all():
        raise ValueError('Invalid negative/non-finite count estimate')
    if (counts % 1 != 0).any():
        raise ValueError('Expected integer count estimates')

    # Filter Pima County using stable full tract GEOID, then explicit one-to-one join.
    pima_table = table.loc[table[key].str.startswith('04019')].copy()
    pima_areas = areas.loc[areas[key].astype('string').str.startswith('04019')].copy()
    if pima_table.empty or pima_areas.empty:
        raise ValueError('No Pima County features/records identified by GEOID prefix 04019')
    if set(pima_table[key]) != set(pima_areas[key]):
        raise ValueError('Pima GEOID mismatch between estimates and polygons')
    pima = pima_areas.merge(
        pima_table[[key, 'NAME', 'total_population_est', 'poverty_universe_est', count_col]],
        on=key, how='left', validate='one_to_one', indicator=True
    )
    if len(pima) != len(pima_areas) or not pima['_merge'].eq('both').all():
        raise ValueError('Join did not preserve all Pima polygons')
    pima.drop(columns='_merge', inplace=True)
    if pima[count_col].isna().any():
        raise ValueError('Pima estimate missing; missing is not zero')
    if pima.geometry.is_empty.any() or not pima.geometry.is_valid.all():
        raise ValueError('Empty or invalid geometry found; no silent repair attempted')

    def label(v):
        if v == 0: return CLASS_LABELS[0]
        if v <= 150: return CLASS_LABELS[1]
        if v <= 300: return CLASS_LABELS[2]
        if v <= 520: return CLASS_LABELS[3]
        if v <= 875: return CLASS_LABELS[4]
        return CLASS_LABELS[5]
    pima['count_class'] = pima[count_col].map(label)
    pima['count_class'] = pd.Categorical(pima['count_class'], categories=CLASS_LABELS, ordered=True)
    class_counts = pima['count_class'].value_counts(sort=False)
    if int(class_counts.sum()) != len(pima):
        raise ValueError('Classification did not assign every tract exactly once')

    # Export one record per tract, preserving source estimate values and a map class.
    export_cols = [key, 'NAME', 'total_population_est', 'poverty_universe_est', count_col, 'count_class']
    pima[export_cols].to_csv(out_dir/'map_data.csv', index=False)

    # Reproject actual geometries for a local metric map, not merely relabel coordinates.
    map_crs = 'EPSG:26912'  # UTM zone 12N, suitable for Pima County
    pima_map = pima.to_crs(map_crs)
    az = areas.to_crs(map_crs)
    counties = az.dissolve(by='COUNTYFP', as_index=False)
    fig = plt.figure(figsize=(11, 10), facecolor='white')
    ax = fig.add_axes([0.04, 0.12, 0.72, 0.79])
    for cat, color in zip(CLASS_LABELS, COLORS):
        subset = pima_map.loc[pima_map['count_class'] == cat]
        if len(subset):
            subset.plot(ax=ax, color=color, edgecolor='white', linewidth=0.35, zorder=2)
    # Missing values, if future input changes, must never be drawn as zero.
    missing = pima_map.loc[pima_map[count_col].isna()]
    if len(missing):
        missing.plot(ax=ax, color='#bdbdbd', edgecolor='white', linewidth=.35, zorder=2)
    pima_map.boundary.plot(ax=ax, color='#805b48', linewidth=.22, zorder=3)
    ax.set_axis_off()
    ax.set_aspect('equal')
    ax.set_title('Estimated residents below poverty', loc='left', fontsize=19, weight='bold', pad=12, color='#242424')
    ax.text(0, 1.012, 'Pima County, Arizona  •  census tracts  •  estimated people (counts, not rates)',
            transform=ax.transAxes, ha='left', va='bottom', fontsize=10.5, color='#454545')
    # Main map extent includes a little breathing room around the county.
    minx,miny,maxx,maxy=pima_map.total_bounds
    dx,dy=maxx-minx,maxy-miny
    ax.set_xlim(minx-.035*dx,maxx+.035*dx); ax.set_ylim(miny-.035*dy,maxy+.035*dy)

    # Legend uses explicit count intervals; a separate zero class distinguishes no estimated events.
    handles=[Patch(facecolor=c, edgecolor='none', label=l) for c,l in zip(COLORS,CLASS_LABELS)]
    leg=fig.legend(handles=handles, title='Estimated residents below poverty\nper tract',
                   loc='upper left', bbox_to_anchor=(.785,.77), frameon=False,
                   fontsize=10, title_fontsize=11, labelspacing=.9, handlelength=1.5)
    # State context inset: county outlines, Pima highlighted.
    inset=fig.add_axes([.785,.43,.19,.23])
    counties.plot(ax=inset, facecolor='#f5f5f2', edgecolor='#b8b8b2', linewidth=.35)
    county_geom=counties.loc[counties['COUNTYFP']=='019']
    county_geom.plot(ax=inset, facecolor='#e34a33', edgecolor='#7f2318', linewidth=.8)
    inset.set_axis_off(); inset.set_title('Arizona context', fontsize=10, loc='left', pad=3)
    bx,by,bX,bY=az.total_bounds
    inset.set_xlim(bx,bX); inset.set_ylim(by,bY); inset.set_aspect('equal')
    # North arrow and metric scale bar on projected main map.
    ax.annotate('N', xy=(.955,.91), xytext=(.955,.82), xycoords='axes fraction', textcoords='axes fraction',
                ha='center', va='center', fontsize=10, weight='bold',
                arrowprops=dict(arrowstyle='-|>', color='#333333', lw=1.2))
    bar_km=20
    sx=minx+.06*dx; sy=miny+.045*dy
    ax.plot([sx,sx+bar_km*1000],[sy,sy],color='#222222',lw=2.2,solid_capstyle='butt',zorder=5)
    ax.plot([sx,sx],[sy-.004*dy,sy+.004*dy],color='#222222',lw=1,zorder=5)
    ax.plot([sx+bar_km*1000,sx+bar_km*1000],[sy-.004*dy,sy+.004*dy],color='#222222',lw=1,zorder=5)
    ax.text(sx+bar_km*500,sy+.012*dy,'20 km',ha='center',va='bottom',fontsize=8.5,color='#333333')

    fig.text(.785,.30,'What this shows',fontsize=11,weight='bold',color='#242424')
    fig.text(.785,.265,'Absolute estimated counts by tract.\nLarger totals often reflect larger\npopulations; this is not a poverty-rate\nor risk map. Tract shading does not\nlocate residents within each tract.',
             fontsize=9.2,va='top',linespacing=1.45,color='#454545')
    fig.text(.04,.045,
             'Source: supplied ACS estimate table and Arizona tract boundaries. Estimate vintage not provided in inputs. '
             'No denominator or rate transformation.', fontsize=8.2, color='#555555')
    fig.savefig(out_dir/'map.png',dpi=240,facecolor='white')
    plt.close(fig)

    print(f'Pima tracts: {len(pima)}; joined exactly: {len(pima)}; unmatched: 0')
    print(f'Estimated below-poverty total across tracts: {int(pima[count_col].sum()):,}')
    print('Distribution:', pima[count_col].describe().to_dict())
    print('Class counts:', {str(k): int(v) for k,v in class_counts.items()})
    print('Outputs:', *(str(out_dir/f) for f in ['map.png','map_data.csv']))

if __name__ == '__main__':
    main()
'''
(W/'analysis.py').write_text(script)
print('saved script',W/'analysis.py')