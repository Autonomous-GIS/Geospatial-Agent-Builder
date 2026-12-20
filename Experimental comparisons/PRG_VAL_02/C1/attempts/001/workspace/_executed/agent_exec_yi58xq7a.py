import os
p=os.environ['AGENT_WORKSPACE']+'/compare_developed_area.py'
s=open(p).read().replace('transform * (', 'transform @ (')
s=s.replace('''        if not ds.crs.is_projected:
            raise ValueError("Raster CRS must be projected for area calculation")
        # This implementation reports m²; reject non-metre projected units
        # rather than silently mislabeling values.
        units = [axis.unit_name.lower() for axis in ds.crs.axis_info[:2]]''','''        raster_crs = CRS.from_wkt(ds.crs.to_wkt())
        if not raster_crs.is_projected:
            raise ValueError("Raster CRS must be projected for area calculation")
        # This implementation reports m²; reject non-metre projected units
        # rather than silently mislabeling values.
        units = [axis.unit_name.lower() for axis in raster_crs.axis_info[:2]]''')
open(p,'w').write(s)
print('patched')