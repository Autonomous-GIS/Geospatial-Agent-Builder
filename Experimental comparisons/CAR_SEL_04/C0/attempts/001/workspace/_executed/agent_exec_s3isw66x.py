from pathlib import Path
src=Path('/tmp/gis_run_h8hbmjt5/workspace/_executed/agent_exec_a1jeuq3k.py').read_text()
start=src.index('#!/usr/bin/env python3')
end=src.rindex("\n'''\n(w/'analysis.py')")
script=src[start:end]
script=script.replace("note = f'''# Map decision note", 'note = f"""# Map decision note').replace("\n'''\n(OUT / \"decision_note.md\")", '\n"""\n(OUT / "decision_note.md")')
Path('/tmp/gis_run_h8hbmjt5/workspace/analysis.py').write_text(script)
print(len(script),script[:55],script[-200:])