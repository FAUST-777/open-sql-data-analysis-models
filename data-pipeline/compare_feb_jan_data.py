# -*- coding: utf-8 -*-
import pandas as pd

# 讀取2月份和1月份資料
feb_path = "~/Downloads/2025_02_Raw.csv"
jan_path = "~/Downloads/2025_01_Raw.csv.csv"  # 修正路徑

print("正在讀取2月份資料...")
try:
    feb_df = pd.read_csv(feb_path)
    print(f"2月份資料總筆數: {len(feb_df)}")
    print(f"2月份欄位: {feb_df.columns.tolist()}")
except Exception as e:
    print(f"讀取2月份資料失敗: {e}")
    exit()

print("\n正在讀取1月份資料...")
try:
    jan_df = pd.read_csv(jan_path)
    print(f"1月份資料總筆數: {len(jan_df)}")
    print(f"1月份欄位: {jan_df.columns.tolist()}")
except Exception as e:
    print(f"讀取1月份資料失敗: {e}")
    exit()

# 檢查欄位是否一致
if list(feb_df.columns) != list(jan_df.columns):
    print("\n⚠️  欄位不一致！")
    print(f"2月份欄位: {feb_df.columns.tolist()}")
    print(f"1月份欄位: {jan_df.columns.tolist()}")
else:
    print("\n✅ 欄位一致")

# 比較前20筆資料
print("\n=== 比較前20筆資料 ===")

# 顯示2月份前20筆
print("\n2月份前20筆資料:")
print(feb_df.head(20).to_string())

# 顯示1月份前20筆
print("\n\n1月份前20筆資料:")
print(jan_df.head(20).to_string())

# 檢查前20筆是否完全一樣
feb_first_20 = feb_df.head(20)
jan_first_20 = jan_df.head(20)

if feb_first_20.equals(jan_first_20):
    print("\n✅ 前20筆資料完全相同")
else:
    print("\n❌ 前20筆資料不同")
    
    # 找出不同的地方
    print("\n=== 差異分析 ===")
    
    # 檢查每筆資料
    for i in range(min(20, len(feb_first_20), len(jan_first_20))):
        if not feb_first_20.iloc[i].equals(jan_first_20.iloc[i]):
            print(f"\n第{i+1}筆資料不同:")
            print(f"2月份: {feb_first_20.iloc[i].to_dict()}")
            print(f"1月份: {jan_first_20.iloc[i].to_dict()}")
            break
    else:
        print("前20筆資料完全相同")

# 檢查資料類型
print("\n=== 資料類型比較 ===")
print("2月份資料類型:")
print(feb_df.dtypes)
print("\n1月份資料類型:")
print(jan_df.dtypes)

# 檢查是否有重複資料
print("\n=== 重複資料檢查 ===")
feb_duplicates = feb_df.duplicated().sum()
jan_duplicates = jan_df.duplicated().sum()
print(f"2月份重複資料: {feb_duplicates}筆")
print(f"1月份重複資料: {jan_duplicates}筆")

print("\n比較完成！") 