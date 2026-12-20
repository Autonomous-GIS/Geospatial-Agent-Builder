#!/usr/bin/env python3
"""Prepare a documented, NON-DESTRUCTIVE starter set of GIS benchmark inputs.

The output is candidate task input data, NOT approved benchmark questions or ground truth.
Raw data/manifest remain unchanged. Run inside Agent-Maker GitHub Codespaces:
    python 'Agent-builder/Benchmark/prepare_inputs.py' self-test
    python 'Agent-builder/Benchmark/prepare_inputs.py' prepare

Outputs: Agent-builder/Benchmark/data/prepared/* + preparation_report.json/md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sys
import tempfile
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA = ROOT / 'data'
BOROUGHS = {'brooklyn': '3', 'queens': '4', 'bronx': '2'}
NYC_CODES = {'36005', '36047', '36061', '36081', '36085'}


def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def digest(path: Path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def atomic_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, suffix='.tmp', encoding='utf-8', delete=False) as f:
        tmp = Path(f.name)
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')
    tmp.replace(path)


def read_manifest(data: Path):
    path = data / 'manifest.json'
    if not path.exists():
        raise FileNotFoundError(f'Manifest is missing: {path}; run download_datasets.py first')
    obj = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(obj.get('sources'), dict):
        raise ValueError('Manifest lacks sources')
    return obj


class Preparation:
    def __init__(self, data: Path):
        self.data = data.resolve()
        self.output = self.data / 'prepared'
        self.output.mkdir(parents=True, exist_ok=True)
        self.manifest = read_manifest(self.data)
        self.records = {}
        self.outputs = []
        self.review = []
        self.errors = []
        self.checked_sources = {}

    def source(self, sid, name=None):
        entry = self.manifest['sources'].get(sid, {})
        files = entry.get('files', [])
        if not files:
            raise FileNotFoundError(f'{sid}: no recorded downloaded files')
        match = next((x for x in files if name is None or x['name'] == name), None)
        if match is None:
            raise FileNotFoundError(f'{sid}: missing {name} in manifest')
        p = (self.data / match['relative_path']).resolve()
        if not p.is_relative_to(self.data):
            raise ValueError(f'Unsafe source path: {match["relative_path"]}')
        if not p.is_file():
            raise FileNotFoundError(f'Source file not found: {p}')
        current_sha = digest(p)
        if current_sha != match['sha256']:
            raise ValueError(f'{sid}: SHA256 mismatch for {p.name}; refusing to process')
        self.checked_sources.setdefault(sid, {})[p.name] = current_sha
        return p

    def emit(self, path, source_ids, n=None, caution=None):
        if not path.exists():
            raise FileNotFoundError(path)
        record = {'path': str(path.relative_to(self.data)), 'sha256': digest(path),
                  'bytes': path.stat().st_size, 'sources': list(source_ids),
                  'records': int(n) if n is not None else None,
                  'status': 'prepared_unreviewed'}
        if caution:
            record['scientific_caution'] = caution
            self.review.append(f'{path.name}: {caution}')
        self.outputs.append(record)
        return record

    def write_csv(self, frame, name, src_ids, caution=None):
        path = self.output / name
        frame.to_csv(path, index=False)
        self.emit(path, src_ids, len(frame), caution)
        return path

    def write_gpkg(self, frame, name, src_ids, caution=None):
        if frame.empty:
            raise ValueError(f'Refusing to emit empty spatial layer {name}')
        if frame.crs is None:
            raise ValueError(f'Refusing to emit layer without CRS: {name}')
        if frame.geometry.isna().any() or frame.geometry.is_empty.any():
            raise ValueError(f'Null or empty geometry in {name}')
        if not frame.geometry.is_valid.all():
            raise ValueError(f'Invalid geometry in {name}; repair before export')
        path = self.output / name
        if path.exists():
            path.unlink()  # Only regenerated output under data/prepared, never raw files
        frame.to_file(path, driver='GPKG', layer=path.stem, engine='pyogrio', index=False)
        self.emit(path, src_ids, len(frame), caution)
        return path

    def run_step(self, step, method):
        try:
            self.records[step] = {'status': 'completed', **method()}
            print(f'OK     {step}: {self.records[step]}', flush=True)
        except Exception as exc:
            self.records[step] = {'status':'failed', 'error':f'{type(exc).__name__}: {exc}'}
            self.errors.append(f'{step}: {type(exc).__name__}: {exc}')
            print(f'FAILED {step}: {type(exc).__name__}: {exc}', file=sys.stderr, flush=True)

    def nta(self):
        import geopandas as gpd
        gdf = gpd.read_file(self.source('N01'))
        if gdf.crs is None or len(gdf) < 200:
            raise ValueError('Unexpected NTA layer size or missing CRS')
        if 'borocode' not in gdf or 'nta2020' not in gdf:
            raise ValueError('Missing NTA borough or identity fields')
        for name, code in BOROUGHS.items():
            selected = gdf.loc[gdf['borocode'].astype(str).str.strip() == code].copy()
            self.write_gpkg(selected, f'nta_{name}.gpkg', ['N01'],
                            '2020 NTA geographic units; not equivalent to 2024 ACS census tracts.')
        return {'all_nta': len(gdf), 'boroughs': list(BOROUGHS)}

    @staticmethod
    def make_polygonal_valid(geometry):
        from shapely import make_valid
        from shapely.geometry import Polygon, MultiPolygon, GeometryCollection
        from shapely.ops import unary_union
        if geometry is None or geometry.is_empty:
            raise ValueError('Null or empty polygon geometry')
        repaired = make_valid(geometry) if not geometry.is_valid else geometry
        pieces = []
        def collect(geom):
            if geom.is_empty:
                return
            if isinstance(geom, Polygon):
                pieces.append(geom)
            elif isinstance(geom, (MultiPolygon, GeometryCollection)):
                for sub in geom.geoms:
                    collect(sub)
        collect(repaired)
        if not pieces:
            raise ValueError('Repair produced no polygonal area')
        clean = unary_union(pieces)
        if clean.is_empty or not clean.is_valid or clean.geom_type not in ('Polygon','MultiPolygon'):
            raise ValueError('Repair did not yield valid polygon(s)')
        return clean

    def parks(self):
        import geopandas as gpd
        import pandas as pd
        path = self.source('N02')
        parks = gpd.read_file(path)
        if parks.crs is None or len(parks) < 1000:
            raise ValueError('Unexpected park layer size or missing CRS')
        original = parks.geometry.copy()
        bad = ~original.is_valid
        fixed = []
        for geom in original:
            fixed.append(self.make_polygonal_valid(geom))
        parks = parks.set_geometry(gpd.GeoSeries(fixed, index=parks.index, crs=parks.crs))
        old_area = gpd.GeoSeries(original, crs=parks.crs).to_crs('EPSG:2263').area
        new_area = parks.to_crs('EPSG:2263').geometry.area
        audit = pd.DataFrame({
            'source_row': [str(i) for i in range(len(parks))],
            'source_identifier': parks.get('gispropnum', pd.Series(['']*len(parks))).astype(str).tolist(),
            'geometry_was_invalid': bad.to_numpy().tolist(),
            'original_geometry_type': original.geom_type.to_list(),
            'output_geometry_type': parks.geom_type.to_list(),
            'before_area_sqft_approx': old_area.to_list(),
            'after_area_sqft_approx': new_area.to_list(),
        })
        audit['area_relative_change'] = ((audit['after_area_sqft_approx'] -
                                         audit['before_area_sqft_approx']).abs() /
                                        audit['before_area_sqft_approx'].replace(0, float('nan')))
        audit['needs_manual_review'] = audit['geometry_was_invalid'] | (audit['area_relative_change'] > 0.02)
        self.write_csv(audit, 'parks_geometry_repair_audit.csv', ['N02'],
                       'Inspect changed polygons and >2% relative area changes; pre-repair area may be unreliable for invalid geometry.')
        self.write_gpkg(parks, 'parks_all_properties_repaired.gpkg', ['N02'],
                        'Contains all city park property/acquisition records: does NOT certify public access, unique parks, or absence of overlaps.')
        return {'park_records':len(parks),'invalid_before':int(bad.sum()),
                'invalid_after':int((~parks.geometry.is_valid).sum()),
                'manual_review_rows':int(audit['needs_manual_review'].sum())}

    def schools_nyc(self):
        import geopandas as gpd
        points = gpd.read_file(self.source('N03'))
        if points.crs is None or len(points) < 100:
            raise ValueError('Unexpected school layer')
        if points.geometry.geom_type.ne('Point').any():
            raise ValueError('Non-point school geometries')
        n = {}
        for name in BOROUGHS:
            boundary = gpd.read_file(self.output/f'nta_{name}.gpkg')
            union = boundary.to_crs(points.crs).geometry.union_all()
            subset = points.loc[points.geometry.intersects(union)].copy()
            self.write_gpkg(subset, f'schools_{name}.gpkg', ['N01','N03'],
                            'Hosted school points; school year, multiple schools per campus, and point location semantics need review.')
            n[name] = len(subset)
        return n

    def facilities(self):
        import pandas as pd
        fac = pd.read_csv(self.source('N04'), dtype=str, low_memory=False)
        if 'borocode' not in fac or 'uid' not in fac or len(fac) < 1000:
            raise ValueError('Unexpected FacDB schema or size')
        n = {}
        for name in ('brooklyn', 'bronx'):
            sub = fac.loc[fac['borocode'].str.strip() == BOROUGHS[name]].copy()
            if sub.empty:
                raise ValueError(f'FacDB borough code mismatch: {name}')
            self.write_csv(sub,f'facilities_{name}.csv',['N04'],
                           'Each row may be a service/program rather than a unique physical site; do not deduplicate without review.')
            n[name] = len(sub)
        return n

    def tract_acs(self):
        import geopandas as gpd
        import pandas as pd
        ny_shp = self.source('F01','tl_2024_36_tract.zip')
        tracts = gpd.read_file('zip://' + str(ny_shp))
        if 'GEOID' not in tracts or tracts['GEOID'].isna().any():
            raise ValueError('TIGER NY GEOID absent')
        if tracts['GEOID'].duplicated().any():
            raise ValueError('Duplicate TIGER tract identifiers')
        inputs = [self.source('F02',f'acs_{code}.csv') for code in sorted(NYC_CODES)]
        acs = pd.concat([pd.read_csv(p,dtype=str) for p in inputs], ignore_index=True)
        acs['GEOID'] = acs['state'].str.zfill(2) + acs['county'].str.zfill(3) + acs['tract'].str.zfill(6)
        if acs['GEOID'].duplicated().any() or ~acs['GEOID'].str.fullmatch(r'\d{11}').all():
            raise ValueError('ACS GEOIDs missing or duplicated')
        nyc = tracts.loc[(tracts['STATEFP'].astype(str)=='36') &
                         tracts['COUNTYFP'].astype(str).str.zfill(3).isin([s[2:] for s in NYC_CODES])].copy()
        merged = nyc.merge(acs, on='GEOID', how='left', validate='one_to_one',indicator=True)
        coverage = (merged['_merge']=='both').mean()
        if coverage < 0.98:
            raise ValueError(f'ACS/TIGER NYC join coverage insufficient: {coverage:.1%}')
        merged.drop(columns=['_merge'],inplace=True)
        males = [f'B01001_{i:03d}E' for i in range(20,26)]
        females = [f'B01001_{i:03d}E' for i in range(44,50)]
        cols = ['B01001_001E'] + males + females
        if any(c not in merged.columns for c in cols):
            raise ValueError('ACS age/total population schema missing')
        values = merged[cols].apply(pd.to_numeric,errors='coerce')
        values = values.mask(values.lt(0))  # Suppression/error flags not valid population estimates
        merged['age65plus_estimate'] = values[males+females].sum(axis=1,min_count=12)
        total = values['B01001_001E'].where(values['B01001_001E'].gt(0))
        merged['age65plus_percent'] = merged['age65plus_estimate'].div(total).mul(100)
        n = {}
        for name, code in BOROUGHS.items():
            sub = merged.loc[merged['COUNTYFP'].astype(str).str.zfill(3)=={'brooklyn':'047','queens':'081','bronx':'005'}[name]].copy()
            self.write_gpkg(sub,f'acs_tracts_{name}.gpkg',['F01','F02'],
                            '2020-24 ACS tract estimates and MOEs on 2024 TIGER geography; NOT NTA estimates. Aggregation must be justified.')
            n[name] = len(sub)
        return {'tracts_by_borough':n, 'join_coverage':round(float(coverage),5),
                'older_adult_metric':'B01001 ages 65+, valid estimate counts only'}

    def places(self):
        import geopandas as gpd
        import pandas as pd
        p = self.source('P01')
        df = pd.read_csv(p, dtype=str,low_memory=False)
        if not {'tractfips','casthma_crudeprev'}.issubset(df.columns):
            raise ValueError('CDC PLACES tractfips / asthma indicator missing')
        if df['tractfips'].isna().any() or not df['tractfips'].str.fullmatch(r'\d{11}').all():
            raise ValueError('CDC PLACES invalid tract FIPS')
        if df['tractfips'].duplicated().any():
            raise ValueError('CDC PLACES duplicate tract FIPS')
        nyc = df.loc[df['tractfips'].str[:5].isin(NYC_CODES)].copy()
        self.write_csv(nyc,'places_nyc_tracts.csv',['P01'],
                       'CDC PLACES modeled prevalence (not observed disease cases); not evidence of causality.')
        for name, county in [('brooklyn','047'),('queens','081'),('bronx','005')]:
            tracts=gpd.read_file(self.output/f'acs_tracts_{name}.gpkg')
            subset=nyc.loc[nyc['tractfips'].str[2:5]==county]
            # Include the explicit source release's modeled rates without changing their meaning.
            joined=tracts.merge(subset, left_on='GEOID',right_on='tractfips',how='left',validate='one_to_one',indicator=True)
            join_rate = float((joined['_merge']=='both').mean())
            if join_rate < 0.90:
                raise ValueError(f'PLACES/TIGER join rate for {name} is {join_rate:.1%}; inspect tract vintage')
            joined.drop(columns=['_merge'],inplace=True)
            self.write_gpkg(joined,f'places_tracts_{name}.gpkg',['F01','F02','P01'],
                            'Modeled CDC tract health indicators; missing joins and different reference years must be disclosed.')
        return {'NYC_PLACES_rows':len(nyc), 'outcome':'casthma_crudeprev'}

    def epa(self):
        import pandas as pd
        path=self.source('M01')
        with zipfile.ZipFile(path) as z:
            members=[x for x in z.namelist() if x.endswith('.csv')]
            if len(members)!=1:
                raise ValueError('Unexpected EPA archive members')
            with z.open(members[0]) as f:
                df=pd.read_csv(f,dtype=str,low_memory=False)
        required=['Parameter Code','State Code','County Code','Site Num','Year','Arithmetic Mean']
        if any(c not in df.columns for c in required):
            raise ValueError('EPA annual file lacks essential monitor fields')
        df['Parameter Code']=df['Parameter Code'].str.strip().str.zfill(5)
        df['State Code']=df['State Code'].str.strip().str.zfill(2)
        df=df.loc[(df['Parameter Code']=='88101') &
                  (df['State Code'].isin(('36','42','34'))) &
                  (df['Year']=='2024')].copy()
        if df.empty:
            raise ValueError('No 2024 88101 PM2.5 monitor rows in region')
        df['site_key']=df['State Code'] + df['County Code'].str.zfill(3) + df['Site Num'].str.zfill(4)
        self.write_csv(df, 'epa_pm25_2024_panjny_candidate_rows.csv', ['M01'],
                       'Multiple metrics/POCs/monitor-completeness rows per site; NOT independent observations or model-ready training data.')
        return {'candidate_rows':len(df),'distinct_sites':int(df['site_key'].nunique())}

    def lancaster_population(self):
        import geopandas as gpd
        import pandas as pd
        pa = gpd.read_file('zip://' + str(self.source('F01','tl_2024_42_tract.zip')))
        tracts = pa.loc[(pa['STATEFP'].astype(str)=='42') &
                        (pa['COUNTYFP'].astype(str).str.zfill(3)=='071')].copy()
        if tracts.empty:
            raise ValueError('No Lancaster tracts in TIGER')
        census=pd.read_csv(self.source('F03'), dtype=str)
        census['GEOID'] = census['state'].str.zfill(2)+census['county'].str.zfill(3)+census['tract'].str.zfill(6)
        joined=tracts.merge(census,on='GEOID',how='left',validate='one_to_one', indicator=True)
        if (joined['_merge']=='both').mean() < 0.98:
            raise ValueError('Lancaster decennial population-to-tract join mismatch')
        joined.drop(columns=['_merge'],inplace=True)
        self.write_gpkg(joined,'lancaster_2020_population_tracts.gpkg',['F01','F03'],
                        '2020 population is a proxy for residents potentially exposed during the 2021 Ida event; not event presence.')
        return {'lancaster_tracts':len(joined)}

    def lancaster_schools(self):
        import geopandas as gpd
        path = self.source('L01')
        with zipfile.ZipFile(path) as archive:
            shapes = [x for x in archive.namelist() if x.lower().endswith('.shp')]
        if len(shapes) != 1:
            raise ValueError('Expected one historical NCES shapefile in school archive')
        tract_layer = gpd.read_file(self.output/'lancaster_2020_population_tracts.gpkg')
        uri = 'zip://' + str(path) + '!' + shapes[0]
        if tract_layer.crs is None:
            raise ValueError('Lancaster tract CRS absent')
        # NCES 2021 shapefile is documented as NAD83 geographic; confirm actual CRS.
        import pyogrio
        info = pyogrio.read_info(uri)
        crs = info.get('crs')
        if not crs:
            raise ValueError('NCES school shapefile CRS absent')
        bounds = tract_layer.to_crs(crs).total_bounds
        school_candidates = gpd.read_file(uri, bbox=tuple(bounds))
        if school_candidates.crs is None:
            raise ValueError('School point layer CRS absent')
        school_candidates = school_candidates.to_crs(tract_layer.crs)
        county = tract_layer.geometry.union_all()
        location_valid = school_candidates.geometry.notna() & ~school_candidates.geometry.is_empty
        candidate_count = len(school_candidates)
        school_candidates = school_candidates.loc[location_valid].copy()
        selected = school_candidates.loc[school_candidates.geometry.intersects(county)].copy()
        if selected.empty:
            raise ValueError('No historical NCES school points within Lancaster study county')
        if selected.geometry.geom_type.ne('Point').any():
            raise ValueError('Historical school layer contains non-point geometries')
        self.write_gpkg(selected,'schools_lancaster_2021.gpkg',['L01','F01','F03'],
                        'Schools in 2020-21 NCES geocoded inventory; check operational status and positional uncertainty before flood-exposure analysis.')
        return {'within_lancaster': len(selected),'within_bbox':candidate_count,
                'school_year_values':sorted(map(str,selected['SCHOOLYEAR'].dropna().unique()))[:8]
                     if 'SCHOOLYEAR' in selected else []}

    def gauge(self):
        import pandas as pd
        p = self.source('H03')
        lines = [line for line in p.read_text(encoding='utf-8-sig',errors='replace').splitlines()
                 if line.strip() and not line.lstrip().startswith('#')]
        if len(lines) < 4:
            raise ValueError('USGS gauge RDB has too few rows')
        names = lines[0].split('\t')
        rows = list(csv.DictReader([lines[0]] + lines[2:],delimiter='\t'))
        variable = next((k for k in names if k.endswith('_00060_00003')),None)
        if variable is None or 'datetime' not in names:
            raise ValueError('Expected daily mean discharge and datetime not found in RDB')
        frame = pd.DataFrame(rows)
        frame['discharge_cfs'] = pd.to_numeric(frame[variable],errors='coerce')
        frame['date'] = frame['datetime']
        if 'site_no' in frame and (~frame['site_no'].eq('01576500')).any():
            raise ValueError('Gauge site mismatch; expected USGS 01576500')
        if len(frame) < 90:
            raise ValueError('Insufficient 2021 daily gauge dates')
        self.write_csv(frame, 'conestoga_gauge_daily_2021.csv',['H03'],
                       'USGS daily mean flow in cubic feet per second; not instantaneous streamflow and not a simulated hydrograph.')
        return {'daily_records':len(frame),'numeric_discharge':int(frame['discharge_cfs'].notna().sum())}

    def run(self):
        self.run_step('nta_borough_boundaries',self.nta)
        self.run_step('parks_geometry_repair',self.parks)
        self.run_step('school_borough_subsets',self.schools_nyc)
        self.run_step('facilities_borough_subsets',self.facilities)
        self.run_step('tract_acs_inputs',self.tract_acs)
        self.run_step('places_tract_inputs',self.places)
        self.run_step('epa_candidate_rows',self.epa)
        self.run_step('lancaster_population',self.lancaster_population)
        self.run_step('lancaster_historical_schools',self.lancaster_schools)
        self.run_step('conestoga_daily_gauge',self.gauge)
        report = {
            'schema_version':1, 'generated_utc':utcnow(),
            'status':'candidate_inputs_only_not_benchmark_accepted',
            'completed_steps':sum(r['status']=='completed' for r in self.records.values()),
            'failed_steps':sum(r['status']=='failed' for r in self.records.values()),
            'steps':self.records, 'outputs':self.outputs,
            'source_checksums':self.checked_sources,'cautions':self.review,'errors':self.errors,
            'outstanding':{
                'source_acquisition':'N05 N06 H01 H02 H04 E01 E02 P02 D01 D02 (and O01 only when task needs network) remain pending',
                'task_design':'50 tasks still need independent reference solutions and controlled diagnostic fixtures',
                'science':'Park public access, school sites, Census/NTA translation, GIS sample comparability and methodology require approval'
            }
        }
        atomic_json(self.output/'preparation_report.json',report)
        lines = ['# GIS benchmark candidate input preparation','',
                 f'Generated (UTC): {report["generated_utc"]}','',
                 '**NOT approved benchmark data, ground truth, or completed 50 task fixtures.**','',
                 f'Completed steps: {report["completed_steps"]}/{len(self.records)}; failed: {report["failed_steps"]}.','',
                 '| Preparation step | Status | Details |','|---|---|---|']
        for name, result in self.records.items():
            note = result.get('error') or str({k:v for k,v in result.items() if k != 'status'})
            lines.append(f'| {name} | {result["status"]} | {note.replace("|","/")} |')
        lines += ['', '## Prepared outputs', '', '| File | Records | Caution |', '|---|---:|---|']
        for x in self.outputs:
            lines.append(f'| {x["path"]} | {x["records"]} | {x.get("scientific_caution","").replace("|","/")} |')
        lines += ['', '## Remaining work',
                  '- Acquire study-area-specific, versioned sources needed by other agent questions.',
                  '- Determine public-park eligibility and audit repaired polygons.',
                  '- Prepare NTA-level demographic quantities with justified geography conversion; do not treat census tracts as NTAs.',
                  '- Create and freeze conflict/diagnosis fixtures, scenarios and independent reference calculations for the 50 questions.',
                  '- Perform task-specific scientific acceptance before agent comparison.', '']
        (self.output/'preparation_report.md').write_text('\n'.join(lines),encoding='utf-8')
        print('\nReports:',self.output/'preparation_report.md', 'and preparation_report.json')
        print('Candidate inputs prepared; this does not authorize the 50-task benchmark.')
        return 1 if self.errors else 0


def self_test():
    import unittest
    import geopandas as gpd
    import pandas as pd
    from shapely.geometry import Polygon, MultiPolygon
    class Checks(unittest.TestCase):
        def test_repair_bowtie(self):
            bow = Polygon([(0,0),(2,2),(0,2),(2,0),(0,0)])
            self.assertFalse(bow.is_valid)
            after = Preparation.make_polygonal_valid(bow)
            self.assertTrue(after.is_valid)
            self.assertGreater(after.area,0)
            self.assertIn(after.geom_type,('Polygon','MultiPolygon'))
        def test_repair_valid_stays_usable(self):
            g=Polygon([(0,0),(2,0),(2,2),(0,2)])
            out=Preparation.make_polygonal_valid(g)
            self.assertTrue(out.equals(g))
        def test_reject_nonpolygon(self):
            from shapely.geometry import LineString
            with self.assertRaises(ValueError):
                Preparation.make_polygonal_valid(LineString([(0,0),(1,1)]))
        def test_source_checksum_and_original_unchanged(self):
            with tempfile.TemporaryDirectory() as d:
                d=Path(d);p=d/'raw/N01/example.geojson';p.parent.mkdir(parents=True)
                p.write_text('source');h=digest(p)
                atomic_json(d/'manifest.json',{'sources':{'N01':{'files':[{'name':p.name,'relative_path':'raw/N01/example.geojson','sha256':h}]}}})
                t=Preparation(d)
                self.assertEqual(t.source('N01'),p.resolve())
                p.write_text('tampered')
                with self.assertRaises(ValueError): t.source('N01')
        def test_geopackage_export_non_destructive(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                atomic_json(root/'manifest.json',{'sources':{}})
                prep=Preparation(root)
                gp=gpd.GeoDataFrame({'id':['a','b']},geometry=[
                  Polygon([(0,0),(1,0),(1,1),(0,1)]),
                  Polygon([(2,2),(3,2),(3,3),(2,3)])],crs='EPSG:4326')
                p=prep.write_gpkg(gp,'test.gpkg',[], 'fixture only')
                check=gpd.read_file(p)
                self.assertEqual(len(check),2)
                self.assertEqual(prep.outputs[0]['status'],'prepared_unreviewed')
        def test_acs_age_fields(self):
            # 6+6 age bins, missing values must not become fabricated zeros.
            names=[f'B01001_{i:03d}E' for i in list(range(20,26))+list(range(44,50))]
            self.assertEqual(len(names),12)
            self.assertEqual(len(set(names)),12)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action',nargs='?',choices=('prepare','self-test'),default='prepare')
    parser.add_argument('--data',type=Path,default=DEFAULT_DATA,
                        help='Downloader data directory containing manifest.json and raw/.')
    args=parser.parse_args(argv)
    if args.action=='self-test':
        return self_test()
    try:
        return Preparation(args.data).run()
    except Exception as exc:
        print(f'Cannot start preparation: {type(exc).__name__}: {exc}',file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
