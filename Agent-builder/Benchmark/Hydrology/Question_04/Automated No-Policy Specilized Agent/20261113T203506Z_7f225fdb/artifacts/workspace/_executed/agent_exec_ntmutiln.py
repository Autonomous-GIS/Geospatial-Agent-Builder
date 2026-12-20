import os, pyproj
p=pyproj.datadir.get_data_dir();print(os.listdir(p)[:10]);print(os.path.exists(os.path.join(p,'proj.db')))
