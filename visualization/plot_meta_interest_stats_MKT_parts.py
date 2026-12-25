# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 目標分檔
base_path = '~/Downloads/'
part_files = [f'{base_path}2025_06_meta_item_part{i}MKT.csv' for i in range(1, 10)]

# 合併所有分檔的meta_interest
all_meta = []
for f in part_files:
    if os.path.exists(f):
        df = pd.read_csv(f)
        all_meta.extend(df['meta_interest'].astype(str).tolist())

# 統計
meta_series = pd.Series(all_meta)
stats = meta_series.value_counts().sort_values(ascending=False)

# 畫圖
plt.figure(figsize=(12, 6))
sns.barplot(x=stats.index, y=stats.values, palette="viridis")
plt.xticks(rotation=45, ha='right')
plt.xlabel('Meta Interest 類別')
plt.ylabel('筆數')
plt.title('各Meta興趣商品類別分布（MKT part1~9彙總）')
plt.tight_layout()

# 存圖
output_img = f"{base_path}2025_06_meta_item_MKT_parts_stats.png"
plt.savefig(output_img)
print(f"已輸出統計圖: {output_img}") 