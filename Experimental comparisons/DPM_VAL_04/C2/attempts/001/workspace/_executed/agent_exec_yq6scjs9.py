import os, textwrap, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Eligibility audit for income-estimate comparisons in Pinal County, AZ.

Inputs: tracts_az.gpkg (layer tracts), acs_az.csv. No source values are modified.
Eligibility means a county tract has a finite, nonnegative median household
income estimate. Population and land are coverage denominators, not eligibility
criteria. Run with AGENT_DATA_DIR and AGENT_WORKSPACE set, or pass --data-dir
and --output-dir.
"""
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR'))
    ap.add_argument('--output-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args = ap.parse_args()
    if not args.data_dir:
        ap.error('Set AGENT_DATA_DIR or pass --data-dir')
    data_dir, out = Path(args.data_dir), Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    gpkg = data_dir / 'tracts_az.gpkg'
    acsfile = data_dir / 'acs_az.csv'
    tracts = gpd.read_file(gpkg, layer='tracts')
    acs = pd.read_csv(acsfile, dtype={'GEOID': 'string', 'state': 'string',
                                     'county': 'string', 'tract': 'string'})
    # Source geometry table defines the geographic universe: Arizona county FIPS 021.
    county = tracts.loc[(tracts['STATEFP'].astype(str).str.zfill(2) == '04') &
                        (tracts['COUNTYFP'].astype(str).str.zfill(3) == '021')].copy()
    if county.empty or county['GEOID'].isna().any() or county['GEOID'].duplicated().any():
        raise ValueError('Pinal tract universe is empty or GEOIDs are missing/duplicated')
    if acs['GEOID'].isna().any() or acs['GEOID'].duplicated().any():
        raise ValueError('ACS GEOIDs are missing or duplicated; resolve before auditing')
    joined = county.merge(acs, on='GEOID', how='left', validate='one_to_one',
                          indicator=True, suffixes=('_geo', '_acs'))
    if len(joined) != len(county):
        raise AssertionError('Join changed county tract row count')
    income = pd.to_numeric(joined['median_household_income_usd_est'], errors='coerce')
    pop = pd.to_numeric(joined['total_population_est'], errors='coerce')
    aland = pd.to_numeric(joined['ALAND'], errors='coerce')
    if not np.isfinite(pop).all() or (pop < 0).any():
        raise ValueError('Population is missing, non-finite, or negative; coverage totals incomplete')
    if not np.isfinite(aland).all() or (aland < 0).any():
        raise ValueError('Land area is missing, non-finite, or negative')
    if not joined.geometry.notna().all() or joined.geometry.is_empty.any() or not joined.geometry.is_valid.all():
        raise ValueError('County geometry has null, empty, or invalid features')
    eligible = joined['_merge'].eq('both') & np.isfinite(income) & income.ge(0)
    reason = np.where(eligible, '', np.where(joined['_merge'].ne('both'),
                     'no_acs_record', np.where(income.isna(), 'missing_income_estimate',
                     'invalid_negative_or_nonfinite_income_estimate')))
    result = pd.DataFrame({
        'GEOID': joined['GEOID'].astype(str),
        'tract_name': joined['NAMELSAD'],
        'median_household_income_usd_est': income,
        'total_population_est': pop,
        'ALAND_m2': aland,
        'land_area_km2': aland / 1_000_000,
        'income_comparison_eligible': eligible,
        'exclusion_reason': reason,
    }).sort_values('GEOID')
    result.to_csv(out / 'results.csv', index=False, na_rep='')
    # Required denominator checks and disjoint/reconciling partitions.
    assert len(result) == 95
    assert int(eligible.sum()) + int((~eligible).sum()) == len(result)
    assert np.isclose(pop[eligible].sum() + pop[~eligible].sum(), pop.sum())
    assert np.isclose(aland[eligible].sum() + aland[~eligible].sum(), aland.sum())
    assert (result.loc[result.income_comparison_eligible, 'median_household_income_usd_est'].notna().all())
    assert int((~eligible).sum()) == int((joined['_merge'] != 'both').sum() +
        (joined['_merge'].eq('both') & ~np.isfinite(income)).sum() +
        (joined['_merge'].eq('both') & np.isfinite(income) & income.lt(0)).sum())

    n, ne = len(result), int(eligible.sum())
    ptotal, pe = float(pop.sum()), float(pop[eligible].sum())
    atotal, ae = float(aland.sum()), float(aland[eligible].sum())
    missing_rows = result.loc[~result.income_comparison_eligible]
    exc_tracts = ', '.join(missing_rows['GEOID'].astype(str)) or 'none'
    note = f'''# Pinal County tract income-comparison eligibility audit

**Rule.** The geographic universe is the 95 Arizona tract records with state FIPS 04 and county FIPS 021 in `tracts_az.gpkg`; GEOID is the one-to-one join key. A tract is eligible when its joined `median_household_income_usd_est` is finite and nonnegative. This is a data-availability rule, not a quality/reliability test. No zero-to-missing or sentinel recoding was applied. Population comes from `total_population_est`; land area is source `ALAND` (assumed square metres). Population and land area are coverage denominators, not eligibility criteria.

| Status | Tracts | Tract population estimate | Land area (km²) |
|---|---:|---:|---:|
| Eligible | {ne} | {pe:,.0f} | {ae/1e6:,.3f} |
| Excluded | {n-ne} | {ptotal-pe:,.0f} | {(atotal-ae)/1e6:,.3f} |
| Total universe | {n} | {ptotal:,.0f} | {atotal/1e6:,.3f} |

Eligible coverage is **{ne/n*100:.2f}% of tracts**, **{pe/ptotal*100:.2f}% of tract population estimates**, and **{ae/atotal*100:.4f}% of land area** (ALAND, not total land-and-water area). The excluded tract(s): {exc_tracts}. The exclusion has {ptotal-pe:,.0f} estimated residents and {(atotal-ae)/1e6:.3f} km² of land. High aggregate population coverage does not imply uniform geographic coverage; the excluded tract is a specific spatial gap and could matter to comparisons involving its community. Do not infer its income from neighboring tracts.

**Limits.** Inputs provide no income estimate for the excluded tract and no stated ACS vintage, source/error margins, collection design, or definition of the intended comparison. Counts and coverage therefore describe these supplied tract records only; the population percentage is a tract-population-weighted coverage proxy, not the share of individuals with measured household income. No income values were imputed, and this audit does not assess estimate precision, representativeness, or comparability across years. `results.csv` lists every tract and its status.
'''
    if len(note.split()) > 400:
        raise AssertionError(f'decision note too long: {len(note.split())} words')
    (out / 'decision_note.md').write_text(note, encoding='utf-8')
    print(f'Wrote {out / "results.csv"}; {ne}/{n} eligible; note words={len(note.split())}')

if __name__ == '__main__':
    main()
'''
(ws/'analysis.py').write_text(script,encoding='utf-8')
print('wrote',ws/'analysis.py')