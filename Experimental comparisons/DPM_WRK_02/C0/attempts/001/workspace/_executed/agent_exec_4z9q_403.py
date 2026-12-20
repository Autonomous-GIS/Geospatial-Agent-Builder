import os
sp=os.path.join(os.environ['AGENT_WORKSPACE'],'build_maricopa_roads_by_tract.py')
s=open(sp).read()
s=s.replace('segments.to_file(OUT / "maricopa_roads_by_tract.gpkg", layer="road_segments", driver="GPKG", index=False)\n', 'gpkg_path = OUT / "maricopa_roads_by_tract.gpkg"\nif gpkg_path.exists():\n    gpkg_path.unlink()  # ensure reruns replace, rather than append duplicate layers\nsegments.to_file(gpkg_path, layer="road_segments", driver="GPKG", index=False)\n')
s=s.replace('tract_layer.to_file(OUT / "maricopa_roads_by_tract.gpkg", layer="tract_inventory", driver="GPKG", mode="a", index=False)', 'tract_layer.to_file(gpkg_path, layer="tract_inventory", driver="GPKG", mode="a", index=False)')
open(sp,'w').write(s)
print('patched')