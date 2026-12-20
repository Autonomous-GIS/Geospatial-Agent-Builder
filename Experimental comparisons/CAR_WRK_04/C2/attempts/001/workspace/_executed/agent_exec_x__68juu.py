from pathlib import Path
p=Path('/tmp/gis_run__3tn51v8/workspace/analysis.py')
s=p.read_text()
s=s.replace("100 * overlap / area if area > 0 else np.nan,", "float(np.clip(100 * overlap / area, 0, 100)) if area > 0 else np.nan,")
p.write_text(s)
print('patched', 'np.clip(100 * overlap' in s)
