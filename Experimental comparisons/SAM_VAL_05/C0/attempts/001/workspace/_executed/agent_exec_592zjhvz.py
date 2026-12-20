import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: developed-land clustering in Pinal County tracts

**Conclusion.** Developed-land shares show strong positive spatial clustering, and the finding is stable across the four tested neighborhood definitions. Across 95 tracts, global Moran’s I ranges from 0.277 (centroid 8-nearest-neighbor) to 0.563 (rook contiguity), versus the random-label expectation of −0.0106. All four one-sided permutation tests gave p = 0.0001 (0 exceedances in 9,999 permutations; this is the simulation-resolution floor, not a zero p-value). Thus the evidence is inconsistent with spatially exchangeable tract shares under these weights. Magnitude varies with the definition, but the conclusion does not.

**Measure and method.** Each share is the fraction of valid 30 m raster pixel centers inside a tract whose value is 21–24, interpreted as standard NLCD developed classes. Pixel counts use the supplied projected raster; tracts were sorted by GEOID. Moran’s I uses row-standardized binary weights; contiguity weights are queen (any shared boundary point) and rook (shared edge), while centroid k-nearest links (k=4, 8) are symmetrized by union. Significance is an upper-tail conditional permutation test of tract shares (seed 20250621). Shares are unweighted across tracts in the autocorrelation test. Their tract-average is 47.2%, whereas the pixel-pooled area share is 4.45%, reflecting markedly different tract sizes and development patterns.

**Limits.** The raster contains no descriptive class/source metadata; the NLCD code interpretation is an assumption, and classification error, date mismatch, and raster uncertainty are not modeled. Raster-center assignment can differ from exact tract-area overlay. Permutation inference assumes shares are exchangeable under the no-spatial-structure null and does not adjust for covariates, unequal tract sizes/measurement precision, or spatially patterned estimation error. Results describe global association at this tract geography—not causal effects, local hot spots, within-tract pattern, or population exposure—and may change with scale (the modifiable areal unit problem).'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py']:
 path=os.path.join(ws,f); print(f,os.path.getsize(path))
