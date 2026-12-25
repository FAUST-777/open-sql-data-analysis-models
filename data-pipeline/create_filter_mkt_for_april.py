# -*- coding: utf-8 -*-
import pandas as pd
import os

# 讀取4月份處理結果
input_path = "~/Downloads/2025_04_processed.csv"
df = pd.read_csv(input_path)

# 確保有email、phone、meta_interest欄位
required_cols = ['email', 'phone', 'meta_interest']
available_cols = [col for col in df.columns if col.lower() in ['email', 'phone', 'meta_interest']]

if len(available_cols) >= 2:  # 至少要有email/phone和meta_interest
    # 依 meta_interest 分類分檔
    for meta in df['meta_interest'].unique():
        sub = df[df['meta_interest'] == meta][available_cols]
        # 避免檔名有特殊字元
        safe_meta = str(meta).replace('/', '_').replace(' ', '_')
        out_path = f'~/Downloads/2025_04_Filter_Mkt_{safe_meta}.csv'
        sub.to_csv(out_path, index=False)
        print(f'已輸出: {out_path}')
        print(f'  筆數: {len(sub)}')
else:
    print("找不到必要的欄位，可用欄位:", df.columns.tolist())
    print("請確認CSV檔案包含email、phone、meta_interest欄位") 