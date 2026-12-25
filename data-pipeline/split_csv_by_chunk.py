import pandas as pd
import os

def split_csv(input_path, prefix, chunk_size=100000):
    input_path = os.path.expanduser(input_path)
    reader = pd.read_csv(input_path, chunksize=chunk_size)
    for i, chunk in enumerate(reader, 1):
        out_path = os.path.expanduser(f'{prefix}_part{i}.csv')
        chunk.to_csv(out_path, index=False)
        print(f'已儲存 {out_path}')

# 2018
split_csv('~/Downloads/_member_2018all.csv', '~/Downloads/_member_2018all')
# 2019
split_csv('~/Downloads/_member_2019all.csv', '~/Downloads/_member_2019all') 