import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('facility_names = sorted(set(links["hospital_name"].dropna().astype(str))) if not links.empty else []\nnote =', 'facility_names = sorted(set(links["hospital_name"].dropna().astype(str))) if not links.empty else []\nfacility_records = links[["hospital_id", "hospital_name"]].drop_duplicates().sort_values("hospital_id") if not links.empty else pd.DataFrame(columns=["hospital_id", "hospital_name"])\nfacility_listing = "; ".join(f"ID {r.hospital_id} (source name: {r.hospital_name})" for r in facility_records.itertuples(index=False)) or "None"\nnote =')
s=s.replace("Facilities appearing in links: {', '.join(facility_names) if facility_names else 'None'}.", "Qualifying facility records: {facility_listing}. The supplied name field is recorded as `Pennsylvania` for these facility IDs, so IDs are the unambiguous identifiers in the tract listing.")
open(p,'w').write(s)
print('patched')