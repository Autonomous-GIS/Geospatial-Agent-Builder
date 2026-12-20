import re,pathlib,os,subprocess
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);html=(W/'index.html').read_text();src=re.search(r'<script>(.*?)</script>',html,re.S).group(1)
(W/'app_inline.js').write_text(src)
(W/'check_syntax.js').write_text("const fs = imports.gi.Gio.File.new_for_path(ARGV[0]); const [ok, bytes] = fs.load_contents(null); const source = new TextDecoder().decode(bytes); new Function(source); print('JavaScript syntax OK');\n")
p=subprocess.run(['/usr/bin/gjs',str(W/'check_syntax.js'),str(W/'app_inline.js')],capture_output=True,text=True)
print('exit',p.returncode,'out',p.stdout,'err',p.stderr[:800])