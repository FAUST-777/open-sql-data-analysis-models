# -*- coding: utf-8 -*-
import pandas as pd
import os

base_path = '~/Downloads/'
for i in range(1, 10):
    src = f'{base_path}2025_06_meta_item_part{i}.csv'
    dst = f'{base_path}2025_06_meta_item_part{i}MKT.csv'
    if os.path.exists(src):
        df = pd.read_csv(src)
        # 只保留 email, phone, meta_interest
        keep_cols = [col for col in df.columns if col.lower() in ['email', 'phone', 'meta_interest']]
        df2 = df[keep_cols]
        df2.to_csv(dst, index=False)
        print(f'已輸出: {dst}') 