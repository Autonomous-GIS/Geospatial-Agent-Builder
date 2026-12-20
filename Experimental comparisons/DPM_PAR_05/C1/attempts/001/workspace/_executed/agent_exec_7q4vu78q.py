from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
old='''    note = f"""# King County OPEN hospital inventory — decision note
'''
new='''    # Describe both threshold-specific close pairs for the concise decision note.
    def pair_desc(threshold):
        pairs = [(i, j, dist[i, j]) for i in range(n) for j in range(i + 1, n) if dist[i, j] <= threshold]
        if not pairs:
            return "none"
        i, j, d = min(pairs, key=lambda p: p[2]) if threshold == 100 else max(pairs, key=lambda p: p[2])
        return f"IDs {rows.hospital_id.iloc[i]} and {rows.hospital_id.iloc[j]} ({d:.1f} m; {rows.type.iloc[i]} vs {rows.type.iloc[j]})"
    pair100, pair250 = pair_desc(100), pair_desc(250)

    note = f"""# King County OPEN hospital inventory — decision note
'''
s=s.replace(old,new)
old2='''    # Pair descriptions are derived from the nearest qualifying pairs for concise note.
    def pair_desc(threshold):
        pairs = [(i, j, dist[i, j]) for i in range(n) for j in range(i + 1, n) if dist[i, j] <= threshold]
        if not pairs:
            return "none"
        i, j, d = min(pairs, key=lambda p: p[2]) if threshold == 100 else max(pairs, key=lambda p: p[2])
        return f"IDs {rows.hospital_id.iloc[i]} and {rows.hospital_id.iloc[j]} ({d:.1f} m; {rows.type.iloc[i]} vs {rows.type.iloc[j]})"
    # Replace placeholders after computing pair descriptions.
    note = note.replace("{pair100}", pair_desc(100)).replace("{pair250}", pair_desc(250))
'''
s=s.replace(old2,'')
p.write_text(s)
print('fixed', 'pair100' in s)
