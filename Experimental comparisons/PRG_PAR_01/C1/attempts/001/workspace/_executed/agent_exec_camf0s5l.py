from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'nearest_hospital.py'
s=p.read_text().replace('''    projected_crs = gpd.GeoSeries([], crs=analysis_crs).crs
    axis_unit = projected_crs.axis_info[0].unit_name.lower()
    unit_to_m = projected_crs.axis_info[0].unit_conversion_factor
''','''    projected_crs = gpd.GeoSeries([], crs=analysis_crs).crs
    if not projected_crs.is_projected:
        raise ValueError("analysis_crs must be projected; geographic degree distances are not valid")
    unit_to_m = projected_crs.axis_info[0].unit_conversion_factor
''')
p.write_text(s)
