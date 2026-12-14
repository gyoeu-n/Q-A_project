import os
from glob import glob
# from langchain_community.document_loaders import DirectoryLoader, TextLoader

files = list(glob(os.path.join(r'./data', '*.txt')))
# print(files)
for i in files:
    with open(i, 'r', encoding='utf-8') as f: 
        content = f.read() 
        print(content)
