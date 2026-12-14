import os
from glob import glob

files = glob(os.path.join(r'C:\Windows\System32\fastapi-postgres-study\data', '*.txt'))
print(files)
