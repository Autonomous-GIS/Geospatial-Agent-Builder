import os
print(os.path.exists('/mnt/data'),os.path.isdir('/mnt/data'))
if os.path.isdir('/mnt/data'): print(os.listdir('/mnt/data')[:4])