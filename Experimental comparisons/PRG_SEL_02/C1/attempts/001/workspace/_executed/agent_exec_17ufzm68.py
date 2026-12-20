from pathlib import Path
import os, sys
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'developed_area.py'
s=p.read_text()
s=s.replace('''        # Window iterator honors native block layout (the supplied raster is tiled).
        for _, win in raster.block_windows(1):
            arr = raster.read(1, window=win)
''','''        # Explicit bounded tiles; 512 is aligned to this input's native tile layout.
        for row_off in range(0, raster.height, window_size):
          for col_off in range(0, raster.width, window_size):
            win = rasterio.windows.Window(
                col_off, row_off,
                min(window_size, raster.width - col_off),
                min(window_size, raster.height - row_off),
            )
            arr = raster.read(1, window=win)
''')
# The existing loop body was 12 spaces indentation, needs +2 for nested loop after initial arr line onward until end raster context.
start=s.index('            arr = raster.read(1, window=win)')
end=s.index('\n    # Construct output', start)
chunk=s[start:end]
lines=chunk.splitlines()
# first line already appropriate (12 spaces nested body); all remaining lines currently 12+; need add two spaces except first? Body should 12 spaces beneath for at 10 spaces. Current arr 12. So all chunk is suitably nested? Existing loop had for at 8 and body 12; new inner for has 10 spaces, body requires 12. yes.
s=s[:start] + chunk + s[end:]
p.write_text(s)
print('\n'.join(s.splitlines()[95:145]))
