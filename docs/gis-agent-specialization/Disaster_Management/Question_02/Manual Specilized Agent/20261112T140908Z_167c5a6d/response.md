I can’t calculate the comparison yet: the exposure tool blocked the reconstructed footprint because its hazard status is missing, and the normalization tool requires a recognized status. I haven’t computed either exposure.

Please clarify the status to use for each layer:
- **ida_2021_lancaster_footprint.gpkg** — is this a historical reconstruction, model output, or another status?
- **ida_boundary_sensitivity.gpkg** — what status should be assigned to this alternative boundary?

Both layers lack source provenance and issue/valid timestamps. The population layer is from 2020 and uses `P1_001N`. If you provide the status classifications, I can compare area-weighted population screening estimates using the same population data and no added uncertainty adjustment. The result would be screening only—not confirmed flood impact.
