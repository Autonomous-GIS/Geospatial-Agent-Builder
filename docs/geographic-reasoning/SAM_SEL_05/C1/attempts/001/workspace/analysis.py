#!/usr/bin/env python3
"""Site-level descriptive GIS analysis of 2024 King County PM2.5 and developed land.
Inputs are read-only; outputs are written beside this script (AGENT_WORKSPACE).
"""
import os, json, itertools
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.windows import transform as window_transform
from shapely.geometry import Point, mapping
from pyproj import Transformer
from scipy.stats import pearsonr, spearmanr

DATA = Path(os.environ.get('AGENT_DATA_DIR', '../input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', Path(__file__).resolve().parent))
CSV = DATA / 'pm25_daily.csv'
TIF = DATA / 'landcover_wa.tif'
COUNTIES = DATA / 'counties.geojson'
DEVELOPED = {21, 22, 23, 24}  # standard NLCD-style developed codes; raster metadata lacks a legend
RADII_M = (500, 1000, 2000)

# Restrict to King County records and 2024; one site_num represents one physical location.
df = pd.read_csv(CSV)
df['date'] = pd.to_datetime(df['date_local'], errors='coerce')
df['pm25_daily_mean'] = pd.to_numeric(df['pm25_daily_mean'], errors='coerce')
df = df[(df.state_fips == 53) & (df.county_fips == 33) & (df.date.dt.year == 2024)].copy()
df = df[df.pm25_daily_mean.notna() & df.latitude.notna() & df.longitude.notna()]
if df.empty:
    raise ValueError('No valid King County 2024 records.')
# Collapse repeated daily summaries/POCs at same physical site to a site-day mean;
# then every observed date contributes equally to that site's annual mean.
site_day = (df.groupby(['site_num', 'date'], as_index=False)
              .agg(day_mean=('pm25_daily_mean', 'mean'), records=('pm25_daily_mean', 'size')))
site_stats = (site_day.groupby('site_num', as_index=False)
              .agg(pm25_mean_2024=('day_mean', 'mean'), observed_days=('date', 'nunique'),
                   records=('records', 'sum'), first_day=('date', 'min'), last_day=('date', 'max'),
                   mean_records_per_day=('records', 'mean')))
coords = (df.groupby('site_num', as_index=False)
          .agg(latitude=('latitude', 'median'), longitude=('longitude', 'median'),
               pocs=('poc', 'nunique')))
# Coordinate stability check at each site.
spread = df.groupby('site_num').agg(lat_range=('latitude', lambda s: s.max()-s.min()),
                                      lon_range=('longitude', lambda s: s.max()-s.min()))
site_stats = site_stats.merge(coords, on='site_num').merge(spread, on='site_num')
# Temporal-support sensitivity: keep only full-day records, excluding 1-hour sample-duration rows.
# Average available full-day values per site-day and then weight observed dates equally.
full_day = df[df.sample_duration.isin(['24 HOUR', '24-HR BLK AVG'])]
full_day_site = (full_day.groupby(['site_num', 'date'], as_index=False)
                 .agg(day_mean=('pm25_daily_mean', 'mean'))
                 .groupby('site_num', as_index=False)
                 .agg(pm25_mean_24h_only=('day_mean', 'mean'), observed_days_24h_only=('date', 'nunique')))
site_stats = site_stats.merge(full_day_site, on='site_num', how='left')

# Check sites against supplied King County boundary, and perform metric buffer geometry in raster CRS.
county = gpd.read_file(COUNTIES)
king = county[county['GEOID'].astype(str).str.zfill(5) == '53033']
if king.empty:
    raise ValueError('King County (GEOID 53033) not found in county boundary file.')
king_geom = king.to_crs('EPSG:4326').geometry.union_all()
site_stats['inside_king_county'] = [king_geom.covers(Point(x, y)) for x, y in zip(site_stats.longitude, site_stats.latitude)]

with rasterio.open(TIF) as src:
    if src.crs is None:
        raise ValueError('Land-cover raster has no CRS.')
    transformer = Transformer.from_crs('EPSG:4326', src.crs, always_xy=True)
    cover_results = []
    for row in site_stats.itertuples():
        x, y = transformer.transform(row.longitude, row.latitude)
        point = Point(x, y)
        out = {}
        for radius in RADII_M:
            circle = point.buffer(radius, resolution=64)
            try:
                win = geometry_window(src, [mapping(circle)], north_up=True, rotated=False)
            except Exception:
                valid_pct = developed_pct = np.nan
                total = valid = developed = 0
            else:
                arr = src.read(1, window=win, masked=False)
                inside = geometry_mask([mapping(circle)], out_shape=arr.shape,
                                       transform=window_transform(win, src.transform),
                                       invert=True, all_touched=False)
                vals = arr[inside]
                total = int(vals.size)
                valid_mask = (vals != src.nodata) if src.nodata is not None else np.ones(vals.shape, bool)
                valid = int(valid_mask.sum())
                developed = int(np.isin(vals[valid_mask], list(DEVELOPED)).sum())
                valid_pct = 100 * valid / total if total else np.nan
                developed_pct = 100 * developed / valid if valid else np.nan
            out[f'developed_pct_{radius}m'] = developed_pct
            out[f'valid_landcover_pct_{radius}m'] = valid_pct
            out[f'buffer_pixels_{radius}m'] = total
            out[f'valid_pixels_{radius}m'] = valid
        cover_results.append(out)
site_stats = pd.concat([site_stats.reset_index(drop=True), pd.DataFrame(cover_results)], axis=1)

# Equal-site associations: n is the number of geographic sites, not daily records.
n = len(site_stats)
if n < 3:
    raise ValueError(f'Need at least 3 sites for descriptive association; found {n}.')
def exact_spearman_p(x, y):
    """Two-sided exact permutation p-value for rank correlation (all n! permutations)."""
    xr = pd.Series(x).rank(method='average').to_numpy()
    yr = pd.Series(y).rank(method='average').to_numpy()
    observed = np.corrcoef(xr, yr)[0, 1]
    vals = [np.corrcoef(xr, p)[0, 1] for p in itertools.permutations(yr)]
    return float(np.mean(np.abs(vals) >= abs(observed) - 1e-12))

def assoc(y, x):
    ok = np.isfinite(y) & np.isfinite(x)
    if ok.sum() < 3:
        return np.nan, np.nan, np.nan, np.nan
    rho, _ = spearmanr(x[ok], y[ok])
    r, p = pearsonr(x[ok], y[ok])
    return float(rho), exact_spearman_p(x[ok], y[ok]), float(r), float(p)

stats = {}
for rad in RADII_M:
    y = site_stats.pm25_mean_2024.to_numpy(float)
    x = site_stats[f'developed_pct_{rad}m'].to_numpy(float)
    rho, p_exact, r, p_pearson = assoc(y, x)
    stats[f'spearman_rho_{rad}m'] = rho
    stats[f'spearman_exact_p_{rad}m'] = p_exact
    stats[f'pearson_r_{rad}m'] = r
    stats[f'pearson_p_{rad}m'] = p_pearson
x = site_stats.developed_pct_1000m.to_numpy(float)
y = site_stats.pm25_mean_2024.to_numpy(float)
loo = [spearmanr(np.delete(x, i), np.delete(y, i)).statistic for i in range(n)]
stats['spearman_loo_min_1km'] = float(np.nanmin(loo))
stats['spearman_loo_max_1km'] = float(np.nanmax(loo))
stats['n_sites'] = n
# Compare association when using 24-hour-duration observations only.
y24 = site_stats.pm25_mean_24h_only.to_numpy(float)
rho24, p24, r24, pr24 = assoc(y24, x)
stats['spearman_rho_1000m_24h_only'] = rho24
stats['spearman_exact_p_1000m_24h_only'] = p24
stats['pearson_r_1000m_24h_only'] = r24
stats['pearson_p_1000m_24h_only'] = pr24

# Add the common analysis summary to each site row so results.csv remains one row per site.
for key, value in stats.items():
    site_stats[key] = value
site_stats['developed_class_codes'] = '21;22;23;24'
site_stats['buffer_method'] = 'circular; pixel-center inclusion; valid-cell denominator'
site_stats['concentration_method'] = 'mean records within site-day; then equal-weight mean observed days'
site_stats.to_csv(OUT / 'results.csv', index=False, float_format='%.6f')

summary = {
  'n_sites': int(n), 'n_site_days': int(len(site_day)), 'n_records': int(len(df)),
  'n_county_boundary_inside': int(site_stats.inside_king_county.sum()),
  'coordinate_spread_max_lat_deg': float(site_stats.lat_range.max()),
  'coordinate_spread_max_lon_deg': float(site_stats.lon_range.max()),
  'sites': site_stats[['site_num','observed_days','pm25_mean_2024','developed_pct_500m','developed_pct_1000m','developed_pct_2000m','valid_landcover_pct_1000m']].to_dict(orient='records'),
  'association': stats,
  'mean_observed_days': float(site_stats.observed_days.mean()),
  'full_day_only_association': {k: stats[k] for k in ['spearman_rho_1000m_24h_only','spearman_exact_p_1000m_24h_only','pearson_r_1000m_24h_only','pearson_p_1000m_24h_only']},
  'full_day_only_observed_days_min': int(site_stats.observed_days_24h_only.min()),
  'full_day_only_observed_days_max': int(site_stats.observed_days_24h_only.max()),
  'min_observed_days': int(site_stats.observed_days.min()),
  'max_observed_days': int(site_stats.observed_days.max()),
  'raster_crs': str(src.crs), 'raster_resolution_m': list(src.res), 'raster_nodata': src.nodata,
  'raster_metadata': src.tags()
}
(OUT / 'analysis_summary.json').write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps(summary, indent=2, default=str))
