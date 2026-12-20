const fs = imports.gi.Gio.File.new_for_path(ARGV[0]); const [ok, bytes] = fs.load_contents(null); const source = new TextDecoder().decode(bytes); new Function(source); print('JavaScript syntax OK');
