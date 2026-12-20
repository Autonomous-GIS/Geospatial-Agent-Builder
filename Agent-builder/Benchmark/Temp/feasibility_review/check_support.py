"""Targeted support/coverage checks; does not solve the benchmark questions."""
from pathlib import Path
import json

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from shapely.geometry import box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def read(folder, name):
    return gpd.read_file(ROOT / folder / 'inputs' / name)


def table(folder, name):
    return pd.read_csv(ROOT / folder / 'inputs' / name, dtype=str)


def main():
    out = {}
    f = table('Data_Management/Question_01', 'facilities_brooklyn.csv')
    n = read('Data_Management/Question_03', 'nta_brooklyn.gpkg')
    out['facilities'] = {
        'rows': len(f), 'uid_unique_nonnull': bool(f.uid.notna().all() and f.uid.is_unique),
        'missing_nta_codes': int(f.nta2020.isna().sum()),
        'unmatched_nonnull_nta_codes': int((f.nta2020.notna() & ~f.nta2020.isin(n.nta2020)).sum()),
        'zero_bin_records': int(f.bin.eq('0').sum()),
        'zero_bbl_records': int(f.bbl.eq('0').sum()),
        'missing_operator_type': int(f.optype.isna().sum()),
        'operator_types': sorted(f.optype.dropna().unique().tolist()),
        'note': 'Facility, building, parcel, and coordinate identities are different grains; zero identifiers are not a shared physical site.'}
    p = table('Public_Health/Question_01', 'places_nyc_tracts.csv')
    s = table('Public_Health/Question_05', 'svi_nyc_tracts.csv')
    health = {'places_rows': len(p), 'svi_rows': len(s),
              'places_unique_keys': bool(p.tractfips.is_unique),
              'svi_unique_keys': bool(s.FIPS.is_unique),
              'places_keys_matching_svi': int(p.tractfips.isin(s.FIPS).sum()),
              'svi_keys_without_places': int((~s.FIPS.isin(p.tractfips)).sum()),
              'svithemes_missing': int(s.RPL_THEMES.isna().sum()),
              'places_counties': p.countyname.value_counts().to_dict(),
              'polygon_coverage': {}}
    for borough in ['brooklyn', 'bronx', 'queens']:
        q = 'Public_Health/Question_01' if borough == 'brooklyn' else 'Public_Health/Question_03'
        g = read(q, f'places_tracts_{borough}.gpkg')
        valid = pd.to_numeric(g.casthma_crudeprev, errors='coerce').notna()
        health['polygon_coverage'][borough] = {
            'polygons': len(g), 'with_asthma': int(valid.sum()),
            'unique_geoid': bool(g.GEOID.is_unique),
            'nonnull_tractfips_matches_geoid': bool(g.loc[g.tractfips.notna(), 'tractfips'].eq(g.loc[g.tractfips.notna(), 'GEOID']).all())}
    health['provenance_limit'] = 'No PLACES/SVI release, geographic-vintage, measure-definition or SVI-ranking-universe sidecars accompany these question folders; matching IDs alone does not verify vintage equivalence.'
    out['public_health'] = health
    train = read('Environmental_Science/Question_05', 'epa_2024_training_sites.gpkg')
    hold = read('Environmental_Science/Question_05', 'epa_2024_withheld_sites.gpkg')
    with rasterio.open(ROOT / 'Environmental_Science/Question_05/inputs/epa_2024_idw_8_neighbors.tif') as ds:
        h = hold.to_crs(ds.crs)
        samples = np.array(list(ds.sample([(p.x, p.y) for p in h.geometry])))[:, 0]
        valid = np.isfinite(samples) & (samples != ds.nodata)
        out['environmental_holdout'] = {
            'training_sites': len(train), 'withheld_sites': len(hold),
            'shared_site_ids': len(set(train.site_id) & set(hold.site_id)),
            'withheld_sites_with_raster_support': int(valid.sum()),
            'unsupported_withheld_sites': int((~valid).sum()),
            'note': 'No accuracy metrics calculated. Nonoverlap verifies disjoint supplied sets, not independently authenticated training lineage.'}
    d = ROOT / 'Hydrology/Question_01/inputs/H01_lancaster_dem.tif'
    outlet = read('Hydrology/Question_01', 'conestoga_outlet.gpkg')
    w = read('Hydrology/Question_01', 'H02_regional.gpkg')
    with rasterio.open(d) as ds:
        extent = box(*ds.bounds)
        o = outlet.to_crs(ds.crs)
        units = w.loc[w.huc12.notna()].to_crs(ds.crs)
        out['hydrology_support'] = {
            'dem_cells': ds.width * ds.height, 'agent_max_cells': 800000,
            'dem_exceeds_agent_budget': ds.width * ds.height > 800000,
            'dem_sidecar_present': Path(str(d) + '.metadata.json').exists(),
            'outlet_inside_dem_bounds': bool(o.geometry.map(extent.covers).all()),
            'reference_huc8_rows': int(w.huc8.notna().sum()),
            'reference_huc12_rows': int(w.huc12.notna().sum()),
            'huc12_units_not_fully_covered_by_dem': int((~units.geometry.map(extent.covers)).sum()),
            'storm_selected_unit_rows': int(w.huc12.eq('020503061201').sum()),
            'note': 'No terrain conditioning, flow routing, basin delineation or runoff solution performed. Mixed HUC8/HUC12 polygons cannot be treated as one nonoverlapping catchment.'}
    for borough in ['brooklyn', 'queens']:
        schools = read('Spatial_Analysis/Question_03', f'schools_{borough}.gpkg').to_crs(26918)
        areas = read('Spatial_Analysis/Question_03', f'nta_population_{borough}.gpkg').to_crs(26918)
        out[f'school_coverage_{borough}'] = {
            'school_records': len(schools), 'unique_school_identifiers': int(schools.ATS.nunique()),
            'duplicate_point_geometries': int(schools.geometry.duplicated().sum()),
            'records_outside_neighborhood_union': int((~schools.geometry.intersects(areas.geometry.unary_union)).sum()),
            'note': 'Co-located school records are not automatically duplicates; enrollment, seats and catchments are absent.'}
    # Detect whether external/manual inputs are needed, not whether a benchmark solution is correct.
    profiles = json.loads((HERE / 'input_profiles.json').read_text())
    out['inventory'] = {
        'question_count': len(profiles['questions']),
        'input_file_instances': sum(len(q['inputs']) for q in profiles['questions'].values()),
        'unique_contents': len(profiles['profiles']),
        'unreadable_unique_inputs': sum('error' in p for p in profiles['profiles'].values())}
    (HERE / 'support_checks.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
