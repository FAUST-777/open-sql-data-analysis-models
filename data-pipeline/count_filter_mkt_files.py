# -*- coding: utf-8 -*-
import pandas as pd
import os

base_path = '~/Downloads/'
files = [f for f in os.listdir(base_path) if f.startswith('Filter_Mkt_') and f.endswith('.csv')]

stats = []
for f in files:
    path = os.path.join(base_path, f)
    df = pd.read_csv(path)
    stats.append({'檔名': f, '筆數': len(df)})

stat_df = pd.DataFrame(stats)
print(stat_df.to_string(index=False))

# 也可存成Excel或CSV
stat_df.to_csv(os.path.join(base_path, 'Filter_Mkt_stats.csv'), index=False) 