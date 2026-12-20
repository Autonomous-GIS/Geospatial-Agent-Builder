import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read();s=s.replace('import argparse\nimport os','import argparse\nimport math\nimport os')
s=s.replace('''    raw = from_bounds(*geometry.bounds, transform=src.transform)
    win = raw.round_offsets().round_lengths().intersection(
        Window(0, 0, src.width, src.height)
    )
    if win.width <= 0 or win.height <= 0:
        return 0, 0
''','''    raw = from_bounds(*geometry.bounds, transform=src.transform)
    # Floor the start and ceil the end: rounding to nearest could drop slivers
    # which all_touched=True is specifically meant to include.
    c0, r0 = math.floor(raw.col_off), math.floor(raw.row_off)
    c1 = math.ceil(raw.col_off + raw.width)
    r1 = math.ceil(raw.row_off + raw.height)
    c0, r0 = max(0, c0), max(0, r0)
    c1, r1 = min(src.width, c1), min(src.height, r1)
    if c1 <= c0 or r1 <= r0:
        return 0, 0
    win = Window(c0, r0, c1 - c0, r1 - r0)
''')
open(p,'w').write(s)
