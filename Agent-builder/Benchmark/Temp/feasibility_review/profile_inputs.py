"""Read-only input inspection for question feasibility, not benchmark solutions.

Run with an environment containing geopandas, rasterio, pandas and Pillow:
    python Agent-builder/Benchmark/Temp/feasibility_review/profile_inputs.py
Identical inputs are inspected once; every question-to-file mapping is retained.
"""
from pathlib import Path
import hashlib
import json
import math
import sqlite3

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def clean(v):
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [clean(x) for x in v]
    if isinstance(v, np.generic):
        return clean(v.item())
    if isinstance(v, float) and not math.isfinite(v):
        return None
    return v


def columns(df):
    out = {}
    for c in df.columns:
        if c == getattr(getattr(df, 'geometry', None), 'name', None):
            continue
        s = df[c]
        info = {'dtype': str(s.dtype), 'nulls': int(s.isna().sum()),
                'distinct': int(s.nunique()),
                'examples': [str(x)[:250] for x in s.dropna().unique()[:3]]}
        n = pd.to_numeric(s, errors='coerce')
        if n.notna().any():
            info['numeric_count'] = int(n.notna().sum())
            info['range'] = [float(n.min()), float(n.max())]
        out[c] = info
    return out


def inspect(p):
    suffix = p.suffix.lower()
    if suffix in {'.gpkg', '.geojson'}:
        if suffix == '.gpkg':
            with sqlite3.connect(f'file:{p}?mode=ro', uri=True) as db:
                tables = [r[0] for r in db.execute('SELECT table_name FROM gpkg_contents')]
        else:
            tables = [None]
        layers = []
        for layer in tables:
            df = gpd.read_file(p, **({'layer': layer} if layer else {}))
            layers.append({'layer': layer, 'rows': len(df), 'crs': str(df.crs),
                           'bounds': df.total_bounds.tolist(),
                           'bounds_wgs84': df.to_crs(4326).total_bounds.tolist() if df.crs else None,
                           'geometry_types': df.geom_type.value_counts().to_dict(),
                           'null_geometry': int(df.geometry.isna().sum()),
                           'empty_geometry': int(df.geometry.is_empty.sum()),
                           'invalid_geometry': int((~df.geometry.is_valid).sum()),
                           'duplicate_geometry': int(df.geometry.duplicated().sum()),
                           'columns': columns(df)})
        return {'kind': 'vector', 'layers': layers}
    if suffix == '.csv':
        df = pd.read_csv(p, dtype=str, keep_default_na=True)
        return {'kind': 'table', 'rows': len(df), 'duplicate_rows': int(df.duplicated().sum()),
                'columns': columns(df)}
    if suffix == '.tif':
        with rasterio.open(p) as ds:
            a = ds.read(1, masked=True)
            return {'kind': 'raster', 'crs': str(ds.crs), 'bounds': list(ds.bounds),
                    'shape': [ds.height, ds.width], 'bands': ds.count,
                    'resolution': list(ds.res), 'nodata': ds.nodata,
                    'valid_pixels': int(a.count()), 'total_pixels': int(a.size),
                    'value_range': [float(a.min()), float(a.max())],
                    'tags': ds.tags(), 'band_tags': ds.tags(1)}
    if suffix == '.json':
        return {'kind': 'metadata', 'content': json.loads(p.read_text())}
    if suffix == '.png':
        with Image.open(p) as im:
            return {'kind': 'image', 'size': list(im.size), 'mode': im.mode}
    return {'kind': 'unknown'}


def main():
    profiles = {}
    questions = {}
    for q in sorted(ROOT.glob('*/Question_*/question.txt')):
        key = str(q.parent.relative_to(ROOT))
        item = {'question': q.read_text(), 'inputs': {}}
        for p in sorted((q.parent / 'inputs').rglob('*')):
            if not p.is_file():
                continue
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            rel = str(p.relative_to(ROOT))
            item['inputs'][p.name] = digest
            if digest not in profiles:
                print('Inspecting', rel, flush=True)
                entry = {'sha256': digest, 'bytes': p.stat().st_size, 'paths': []}
                try:
                    entry.update(inspect(p))
                except Exception as exc:
                    entry.update({'kind': 'error', 'error': f'{type(exc).__name__}: {exc}'})
                profiles[digest] = entry
            profiles[digest]['paths'].append(rel)
        questions[key] = item
    output = {'scope': 'Supplied question folders only; no task solutions or external downloads.',
              'questions': questions, 'profiles': profiles}
    (HERE / 'input_profiles.json').write_text(json.dumps(clean(output), indent=2) + '\n')
    print('Questions:', len(questions), 'Unique file contents:', len(profiles))
    print('Errors:', [(x['paths'][0], x['error']) for x in profiles.values() if 'error' in x])


if __name__ == '__main__':
    main()
