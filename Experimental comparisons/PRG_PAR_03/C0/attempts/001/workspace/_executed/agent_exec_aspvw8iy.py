import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read()
s=s.replace('''    # Match both state and county name so a same-name county elsewhere cannot match.
    features = [f for f in fc["features"]
                if str(f.get("properties", {}).get("STATEFP", "")).zfill(2)
                    == ("48" if state == "TX" else str(f.get("properties", {}).get("STATEFP", "")).zfill(2))
                and str(f.get("properties", {}).get("NAME", "")).casefold() == county_norm]
''','''    # FIPS state codes disambiguate counties with repeated names (e.g., Washington).
    state_codes = {"AL":"01","AK":"02","AZ":"04","AR":"05","CA":"06","CO":"08","CT":"09","DE":"10","DC":"11","FL":"12","GA":"13","HI":"15","ID":"16","IL":"17","IN":"18","IA":"19","KS":"20","KY":"21","LA":"22","ME":"23","MD":"24","MA":"25","MI":"26","MN":"27","MS":"28","MO":"29","MT":"30","NE":"31","NV":"32","NH":"33","NJ":"34","NM":"35","NY":"36","NC":"37","ND":"38","OH":"39","OK":"40","OR":"41","PA":"42","RI":"44","SC":"45","SD":"46","TN":"47","TX":"48","UT":"49","VT":"50","VA":"51","WA":"53","WV":"54","WI":"55","WY":"56"}
    if state not in state_codes:
        raise ValueError(f"No county FIPS state mapping for {state!r}")
    features = [f for f in fc["features"]
                if str(f.get("properties", {}).get("STATEFP", "")).zfill(2) == state_codes[state]
                and str(f.get("properties", {}).get("NAME", "")).casefold() == county_norm]
''')
s=s.replace('''    # UTM zone 14N is suitable for Travis County; distances are in metres.
    target_crs = "EPSG:32614" if state == "TX" else "EPSG:5070"
''','''    # Use the county's local UTM zone so planar boundary distances are metres.
    lon0, lat0 = county_geom.representative_point().coords[0]
    zone = max(1, min(60, int((lon0 + 180) // 6) + 1))
    target_crs = f"EPSG:{32600 + zone if lat0 >= 0 else 32700 + zone}"
''')
open(p,'w').write(s)
