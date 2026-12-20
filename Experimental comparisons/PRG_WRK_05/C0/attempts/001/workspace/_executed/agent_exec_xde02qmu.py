import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Reproducible Travis County poverty / open-hospital proximity screen."""
from __future__ import annotations
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

EARTH_RADIUS_KM = 6371.0088
COUNTY_FIPS = "48453"


def haversine_km(lat1, lon1, lat2, lon2):
    """Vectorized great-circle distance (km); inputs in decimal degrees."""
    lat1, lon1, lat2, lon2 = np.broadcast_arrays(*[np.asarray(x, dtype=float) for x in (lat1,lon1,lat2,lon2)])
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2-p1
    dl = np.radians(lon2-lon1)
    a = np.sin(dp/2.0)**2 + np.cos(p1)*np.cos(p2)*np.sin(dl/2.0)**2
    return 2.0*EARTH_RADIUS_KM*np.arcsin(np.sqrt(np.clip(a,0.0,1.0)))


def nearest_open_hospitals(tracts, hospitals):
    """Return nearest recorded OPEN hospital and straight-line distance per tract.

    Tract representative locations are INTPTLAT/INTPTLON supplied by Census.
    Hospitals with invalid coordinates are excluded. All supplied geographies are
    considered, so a nearby out-of-county facility can qualify.
    """
    h = hospitals.copy()
    h = h[h.status.astype(str).str.upper().eq("OPEN")].copy()
    h['latitude'] = pd.to_numeric(h.latitude, errors='coerce')
    h['longitude'] = pd.to_numeric(h.longitude, errors='coerce')
    h = h.dropna(subset=['latitude','longitude']).reset_index(drop=True)
    if h.empty:
        raise ValueError('No OPEN hospitals with valid coordinates')
    # Stable order ensures deterministic choice if distances are exactly tied.
    sort_cols = [c for c in ['hospital_id','name'] if c in h]
    if sort_cols:
        h = h.sort_values(sort_cols, kind='mergesort').reset_index(drop=True)
    lat = pd.to_numeric(tracts.INTPTLAT, errors='coerce').to_numpy(dtype=float)
    lon = pd.to_numeric(tracts.INTPTLON, errors='coerce').to_numpy(dtype=float)
    if not (np.isfinite(lat).all() and np.isfinite(lon).all()):
        raise ValueError('Invalid tract representative coordinates')
    # Matrix has one column per site; hospital input is modest and tract count ~7k.
    distances = haversine_km(lat[:,None], lon[:,None], h.latitude.to_numpy()[None,:], h.longitude.to_numpy()[None,:])
    idx = distances.argmin(axis=1)
    out = pd.DataFrame({'nearest_open_hospital_km': distances[np.arange(len(tracts)),idx],
                        'nearest_hospital_id': h.iloc[idx].hospital_id.to_numpy(),
                        'nearest_hospital_name': h.iloc[idx].name.to_numpy()})
    return out


def build_analysis(data_dir=None):
    data_dir = Path(data_dir or os.environ.get('AGENT_DATA_DIR', Path(__file__).resolve().parent.parent/'input'))
    acs = pd.read_csv(data_dir/'acs_tx.csv', dtype={'GEOID':str})
    geo = gpd.read_file(data_dir/'tracts_tx.gpkg', layer='tracts')
    hospitals = pd.read_csv(data_dir/'hospitals.csv')
    acs['GEOID'] = acs.GEOID.astype(str).str.zfill(11)
    geo['GEOID'] = geo.GEOID.astype(str).str.zfill(11)
    tracts = geo.loc[geo.GEOID.str.startswith(COUNTY_FIPS)].copy()
    df = tracts.merge(acs, on='GEOID', how='inner', validate='one_to_one')
    if len(df) != 290:
        raise ValueError(f'Expected 290 Travis County tracts with ACS rows; got {len(df)}')
    # Use Census internal point fields rather than polygon centroid (which may lie outside).
    df['INTPTLAT'] = pd.to_numeric(df.INTPTLAT, errors='raise')
    df['INTPTLON'] = pd.to_numeric(df.INTPTLON, errors='raise')
    df['poverty_universe_est'] = pd.to_numeric(df.poverty_universe_est, errors='coerce')
    df['below_poverty_est'] = pd.to_numeric(df.below_poverty_est, errors='coerce')
    df['total_population_est'] = pd.to_numeric(df.total_population_est, errors='coerce')
    df['poverty_rate'] = df.below_poverty_est / df.poverty_universe_est.replace(0, np.nan)
    # Q3 of county tract distributions; ties at the boundary are included.
    poverty_cut = df.poverty_rate.quantile(.75)
    nearest = nearest_open_hospitals(df, hospitals)
    df = pd.concat([df.reset_index(drop=True), nearest], axis=1)
    access_cut = df.nearest_open_hospital_km.quantile(.75)
    df['high_poverty'] = df.poverty_rate.ge(poverty_cut)
    df['limited_proximity'] = df.nearest_open_hospital_km.ge(access_cut)
    df['priority_flag'] = df.high_poverty & df.limited_proximity
    df['poverty_rate_q3_cutoff'] = poverty_cut
    df['distance_q3_cutoff_km'] = access_cut
    cols = ['GEOID','NAME_y','total_population_est','poverty_universe_est','below_poverty_est',
            'poverty_rate','nearest_hospital_name','nearest_hospital_id','nearest_open_hospital_km',
            'high_poverty','limited_proximity','priority_flag','poverty_rate_q3_cutoff','distance_q3_cutoff_km']
    result = df[cols].rename(columns={'NAME_y':'tract_name'}).sort_values('GEOID').reset_index(drop=True)
    return result


def population_summary(results):
    """Population and pooled poverty estimates for the priority intersection."""
    selected = results[results.priority_flag]
    return {
        'priority_tract_count': int(len(selected)),
        'priority_population_est': int(selected.total_population_est.sum()),
        'priority_below_poverty_est': int(selected.below_poverty_est.sum()),
        'priority_poverty_universe_est': int(selected.poverty_universe_est.sum()),
        'priority_pooled_poverty_rate': float(selected.below_poverty_est.sum()/selected.poverty_universe_est.sum()),
        'total_tracts': int(len(results)),
        'county_population_est': int(results.total_population_est.sum()),
        'county_below_poverty_est': int(results.below_poverty_est.sum()),
        'county_poverty_universe_est': int(results.poverty_universe_est.sum()),
        'poverty_rate_q3_cutoff': float(results.poverty_rate_q3_cutoff.iloc[0]),
        'distance_q3_cutoff_km': float(results.distance_q3_cutoff_km.iloc[0]),
    }


def main():
    outdir = Path(os.environ.get('AGENT_WORKSPACE', Path(__file__).resolve().parent))
    outdir.mkdir(parents=True, exist_ok=True)
    result = build_analysis()
    result.to_csv(outdir/'results.csv', index=False, float_format='%.6f')
    summary = population_summary(result)
    top = result[result.priority_flag].sort_values(['nearest_open_hospital_km','poverty_rate'], ascending=[False,False])
    lines = [
        '# Travis County: poverty and recorded open-hospital proximity', '',
        '## Decision screen',
        'This is a relative screening exercise, not a clinical-access or facility-capacity assessment. A tract is flagged when its ACS estimated poverty rate (below poverty / poverty universe) is at or above the Travis County tract-level 75th percentile **and** its Census internal-point great-circle distance to the nearest supplied hospital marked OPEN is at or above the county 75th percentile of those nearest-site distances. Percentiles use pandas linear interpolation; ties at each cutoff qualify.',
        '',
        '## Results',
        f"- Poverty-rate cutoff: **{summary['poverty_rate_q3_cutoff']:.1%}**; nearest-hospital distance cutoff: **{summary['distance_q3_cutoff_km']:.2f} km**.",
        f"- Flagged intersection: **{summary['priority_tract_count']} of {summary['total_tracts']} tracts**; estimated population **{summary['priority_population_est']:,}**.",
        f"- Within flagged tracts, estimated people below poverty: **{summary['priority_below_poverty_est']:,}** of a poverty universe of **{summary['priority_poverty_universe_est']:,}** (pooled estimate **{summary['priority_pooled_poverty_rate']:.1%}**).",
        f"- For county context: estimated population **{summary['county_population_est']:,}**; below-poverty estimate **{summary['county_below_poverty_est']:,}**.",
        '', 'Flagged tracts (distance descending):',
    ]
    if len(top):
        for r in top.itertuples():
            lines.append(f'- {r.GEOID} ({r.tract_name}): poverty {r.poverty_rate:.1%}; nearest OPEN hospital {r.nearest_open_hospital_km:.2f} km ({r.nearest_hospital_name}).')
    else:
        lines.append('- None.')
    lines += ['', '## Interpretation and limitations',
        'The CSV contains all 290 matched Travis County tracts, including unflagged comparison tracts, the two component flags, nearest recorded OPEN hospital, and both cutoffs. Distances are straight-line kilometers from Census internal points, not road-network travel times; they do not account for barriers, service availability, beds, specialty, or actual operating status beyond the source label. Hospital records are treated as the supplied inventory across all geographies, with invalid-coordinate records excluded; results are conditional on its coverage and accuracy. ACS values are estimates, and the priority population is the sum of tract population estimates (the below-poverty numerator uses the separate poverty universe). This is a prioritization lead, not a claim that a tract lacks care.',
        '', '## Reproduction', 'Run `python analysis.py` with the supplied inputs available through `AGENT_DATA_DIR`; it writes `results.csv` and this note to `AGENT_WORKSPACE`. Run `pytest -q test_analysis.py` for geographic, filtering, threshold, and input/output checks.'
    ]
    (outdir/'decision_note.md').write_text('\\n'.join(lines)+'\\n', encoding='utf-8')

if __name__ == '__main__':
    main()
'''
open(W+'/analysis.py','w').write(script)
print('created analysis')