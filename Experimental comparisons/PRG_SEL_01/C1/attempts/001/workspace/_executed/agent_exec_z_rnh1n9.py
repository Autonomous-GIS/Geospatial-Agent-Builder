import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'aggregate_roads.py')
s=open(p).read()
s=s.replace('    monitor.stop()\n    if offset != n_source:', '    if offset != n_source:')
s=s.replace('    os.replace(temp_csv, csv_path)\n\n    profile = {', '    os.replace(temp_csv, csv_path)\n    monitor.stop()\n\n    profile = {')
s=s.replace('        "peak_rss_bytes": monitor.peak,', '        "peak_rss_measurement": "psutil RSS sampled every 50 ms during processing and CSV writing; transient peaks shorter than the sampling interval may be missed",\n        "peak_rss_bytes": monitor.peak,')
open(p,'w').write(s)
print('updated')