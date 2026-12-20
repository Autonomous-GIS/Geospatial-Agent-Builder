import os,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text()
s=s.replace('from rasterio.windows import from_bounds','from rasterio.windows import from_bounds, Window\nimport math')
s=s.replace('''            win = from_bounds(x-radius, y-radius, x+radius, y+radius, ds.transform).round_offsets().round_lengths()
            a = ds.read(1, window=win, boundless=True, fill_value=0)''','''            raw = from_bounds(x-radius, y-radius, x+radius, y+radius, ds.transform)
            # Expand to full integer-cell bounds so rounding cannot clip circle-edge pixels.
            c0, r0 = math.floor(raw.col_off), math.floor(raw.row_off)
            c1 = math.ceil(raw.col_off + raw.width)
            r1 = math.ceil(raw.row_off + raw.height)
            win = Window(c0, r0, c1-c0, r1-r0)
            a = ds.read(1, window=win, boundless=True, fill_value=0)''')
p.write_text(s)
import subprocess
proc=subprocess.run(['python',str(p)],capture_output=True,text=True,env=os.environ,timeout=120)
print(proc.returncode,proc.stdout,proc.stderr[:2000])