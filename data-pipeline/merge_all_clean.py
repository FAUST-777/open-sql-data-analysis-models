import pandas as pd
import glob

# 取得所有 _clean_clean.csv 檔案
files = [f"M{i}_clean_clean.csv" for i in range(1, 13)]
all_dfs = []
for file in files:
    try:
        df = pd.read_csv(file)
        all_dfs.append(df)
    except Exception as e:
        print(f"無法讀取 {file}: {e}")

# 合併所有資料
if all_dfs:
    merged = pd.concat(all_dfs, ignore_index=True)
    merged.to_csv("all_months_clean_merged.csv", index=False)
    print("已合併為 all_months_clean_merged.csv")
else:
    print("沒有可合併的檔案！") 