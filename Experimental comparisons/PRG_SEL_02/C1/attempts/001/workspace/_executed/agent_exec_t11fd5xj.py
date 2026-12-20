from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'developed_area.py'; s=p.read_text()
s=s.replace('''    if window_size < 1:
        raise ValueError("window_size must be positive")
''','''    if window_size < 1 or window_size > 2048:
        raise ValueError("window_size must be between 1 and 2048 pixels to keep memory bounded")
''')
start=s.index('          for col_off in range(')
end=s.index('\n    # Construct output',start)
part=s[start:end]
part='\n'.join(('  '+line if line.strip() else line) for line in part.splitlines())
s=s[:start]+part+s[end:]
s=s.replace('''                shapes = []
                ids = []
                for i, (_, _, geom, gbounds) in enumerate(selected):
                    if tile_box.intersects(box(*gbounds)):
                        shapes.append((geom, i + 1))
                        ids.append(i + 1)
''','''                shapes = []
                for i, (_, _, geom, gbounds) in enumerate(selected):
                    if tile_box.intersects(box(*gbounds)):
                        shapes.append((geom, i + 1))
''')
p.write_text(s)
compile(s,str(p),'exec')
print('updated; syntax ok')
