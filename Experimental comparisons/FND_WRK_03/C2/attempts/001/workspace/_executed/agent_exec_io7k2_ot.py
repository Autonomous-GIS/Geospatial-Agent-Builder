from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'workflow.md'; s=p.read_text()
s=s.replace('Raster nodata (0) is excluded. This creates independent direct county raster counts rather than deriving county developed land by adding tract area.', 'Raster nodata (0) is excluded. Every tract and county geometry lies within the raster footprint, but nodata cells occur within the study geographies. This creates independent direct county raster counts rather than deriving county developed land by adding tract area.')
s=s.replace('The pixel diagnostic indicates differences in geographic support rather than duplicate developed-cell counting:', 'The direct county masks contain 138,679 nodata cell centers (0.106% of 130,433,258 county-interior center cells); the tract masks contain 9,765 nodata centers (0.007% of 132,532,330 tract-interior centers when summed). Those cells are excluded and their land-cover class is unknown, so the developed totals have a small but unquantified nodata limitation. The pixel diagnostic indicates differences in geographic support rather than duplicate developed-cell counting:')
s=s.replace('`raster_pixel_count` counts non-nodata cells in the tract mask. `ALAND`', '`geometry_center_pixel_count` counts raster cell centers inside the tract, `raster_nodata_pixel_count` counts nodata centers, and `raster_valid_coverage_pct` is the valid share. `raster_pixel_count` counts valid non-nodata cells. `ALAND`')
s=s.replace('The `*_developed_pixels` diagnostics compare center-in-polygon membership. Geometry-area fields', 'The `direct_county_center_pixel_count`, `direct_county_nodata_pixel_count`, and `direct_county_valid_coverage_pct` document direct county raster coverage; tract equivalents report the sum of tract-mask counts. The `*_developed_pixels` diagnostics compare center-in-polygon membership. Geometry-area fields')
s=s.replace('No overlapping developed-cell centers were found across tract masks.', 'No overlapping developed-cell centers were found across tract masks. All tract and county polygons were within the raster extent. Direct county masks had 138,679 nodata centers (0.106% of centers); tract masks summed to 9,765 nodata centers (0.007%). Nodata is excluded, not presumed undeveloped.')
s=s.replace('The developed-land amounts are conditional on interpreting classes 21–24 as developed.', 'The developed-land amounts are conditional on interpreting classes 21–24 as developed; raster nodata centers are excluded and their land-cover class is unknown.')
p.write_text(s)
# update inspectable work record
sp=W/'skill_task_state.json'; st=json.loads(sp.read_text())
st['completed_operations'].append('Checked tract/county geometries against raster footprint and quantified nodata center coverage for both supports.')
st['summary_results'].update({'county_expected_center_pixels':130433258,'county_valid_pixels':130294579,'county_nodata_pixels':138679,'county_valid_pixel_pct':99.8936781906,'tract_expected_center_pixel_sum':132532330,'tract_valid_pixel_sum':132522565,'tract_nodata_pixel_sum':9765,'tract_valid_pixel_pct':99.9926319865})
st['unresolved_assumptions'].append('Raster nodata centers inside polygons are excluded; their land-cover classes are unknown (0.106% of direct county center cells; 0.007% of summed tract center cells).')
st['validation_gates']['raster_extent_and_nodata_coverage']='extent covers all county/tract geometries; nodata counted and disclosed'
sp.write_text(json.dumps(st,indent=2)+'\n')
print('updated docs and state')