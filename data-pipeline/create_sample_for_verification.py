# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np

# 讀取4月份處理結果
input_path = "~/Downloads/2025_04_processed.csv"
df = pd.read_csv(input_path)

print(f"原始資料總筆數: {len(df)}")

# 隨機抽樣25萬筆
sample_size = 250000
if len(df) > sample_size:
    # 設定隨機種子確保結果可重現
    np.random.seed(42)
    df_sample = df.sample(n=sample_size, random_state=42)
else:
    df_sample = df

print(f"抽樣筆數: {len(df_sample)}")

# 選擇需要的欄位
# 假設原始商品名稱欄位為 'name'，請根據實際欄位名稱調整
name_column = 'name'  # 請根據實際CSV欄位名稱調整

if name_column in df_sample.columns:
    # 選擇需要的欄位
    result_df = df_sample[[name_column, 'cleaned_name', 'meta_interest']].copy()
    
    # 重新命名欄位以便理解
    result_df.columns = ['原始商品名稱', '精煉後商品名稱', 'Meta興趣分類']
    
    # 輸出結果
    output_path = "~/Downloads/2025_04_check.csv"
    result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"已輸出驗證檔案: {output_path}")
    
    # 顯示分類統計
    print("\n抽樣資料分類統計:")
    stats = result_df['Meta興趣分類'].value_counts()
    print(stats)
    
else:
    print(f"找不到欄位 '{name_column}'，請檢查CSV檔案欄位名稱")
    print("可用欄位:", df_sample.columns.tolist()) 