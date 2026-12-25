# -*- coding: utf-8 -*-
import pandas as pd

# 檢查兩個檔案
file1 = "~/Downloads/2025_04_check.csv"
file2 = "~/Downloads/2025_04_check_jieba_only.csv"

print("=== 檢查檔案內容 ===")
try:
    df1 = pd.read_csv(file1)
    df2 = pd.read_csv(file2)
    
    print(f"檔案1欄位: {df1.columns.tolist()}")
    print(f"檔案2欄位: {df2.columns.tolist()}")
    
    print("\n檔案1前5筆:")
    print(df1.head())
    
    print("\n檔案2前5筆:")
    print(df2.head())
    
    # 檢查是否完全相同
    if df1.equals(df2):
        print("\n⚠️  兩個檔案完全相同！")
    else:
        print("\n✅ 兩個檔案有差異")
        
except Exception as e:
    print(f"讀取檔案時發生錯誤: {e}")

print("\n=== 問題分析 ===")
print("1. 兩個檔案都只用了結巴斷詞，沒有真正的BERT語意分類")
print("2. 需要重新產生：")
print("   - 檔案A: 結巴斷詞 + BERT語意分類")
print("   - 檔案B: 只用結巴斷詞") 