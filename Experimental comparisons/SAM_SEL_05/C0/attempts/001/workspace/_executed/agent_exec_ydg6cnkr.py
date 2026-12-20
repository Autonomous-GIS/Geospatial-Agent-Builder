import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: 2024 PM2.5 and developed land, King County

**Conclusion.** The records do not establish a reliable tendency for PM2.5 to be higher at monitors with more surrounding developed land. At the selected 1-km scale, a four-site rank association is positive (Spearman ρ = 0.60), but it is fragile and not robust to a reasonable change in buffer size (ρ = −0.21 at 500 m; −0.20 at 2 km). These are descriptive site-level comparisons, not inferential evidence.

**Comparison.** I restricted the analysis to King County (WA; county FIPS 033), 2024, and monitors with 24-hour block-average observations. Developed land is the share of non-nodata raster cells coded 21–24 in circular 1-km buffers around monitor coordinates; buffers are measured in the raster's projected EPSG:5070 CRS. This is a geographically local comparison within one county, rather than a comparison with a different county or region. The raster has no supplied class legend; codes 21–24 are interpreted as the standard NLCD developed classes. Results also report 500-m and 2-km shares.

At 1 km, developed shares range from 83.3% (site 57) to 100% (site 30), while mean PM2.5 on the 295 dates observed at all four sites ranges from 4.22 µg/m³ (site 80; 99.1% developed) to 6.92 µg/m³ (site 69; 99.7% developed). Site 57 has 6.58 µg/m³ despite the lowest developed share; thus the site pattern is not monotonic. Annual available-day means are in `results.csv`.

**Limits.** Only four sites have usable 2024 block-average records. They are concentrated in the Seattle urban area (pairwise separations about 2.4–11.3 km), and all sampled buffers are already highly developed, leaving little land-cover contrast. Monitor siting is not random and can reflect sources, traffic, elevation, and monitoring purpose; four sites cannot represent King County broadly or identify a causal effect. The 366-day year has 335–356 supported days per site, but only 295 dates overlap across all four. Using common dates reduces temporal-support differences, not placement bias. The 30-m land-cover class is a surrounding-area proxy, not exposure at the inlet, and results depend on the buffer scale and class-code assumption.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['results.csv','decision_note.md','analysis.py']])