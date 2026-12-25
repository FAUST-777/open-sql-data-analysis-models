# -*- coding: utf-8 -*-
import pandas as pd
import os

base_path = '~/Downloads/'
part_files = [f'{base_path}2025_06_meta_item_part{i}MKT.csv' for i in range(1, 10)]

# 合併所有分檔
dfs = []
for f in part_files:
    if os.path.exists(f):
        df = pd.read_csv(f)
        dfs.append(df)
all_df = pd.concat(dfs, ignore_index=True)

# 依 meta_interest 分類分檔
for meta in all_df['meta_interest'].unique():
    sub = all_df[all_df['meta_interest'] == meta][['email', 'phone', 'meta_interest']]
    # 避免檔名有特殊字元
    safe_meta = str(meta).replace('/', '_').replace(' ', '_')
    out_path = f'{base_path}Filter_Mkt_{safe_meta}.csv'
    sub.to_csv(out_path, index=False)
    print(f'已輸出: {out_path}') 