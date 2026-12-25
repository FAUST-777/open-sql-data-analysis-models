import pandas as pd
import jieba
from collections import Counter, defaultdict
import os

# 處理單一檔案，回傳詞頻統計表
def word_stats(csv_file):
    if not os.path.exists(csv_file):
        print(f"找不到 {csv_file}，略過...")
        return None
    df = pd.read_csv(csv_file)
    word_price = defaultdict(list)
    word_month = defaultdict(list)
    all_words = []
    for idx, row in df.iterrows():
        name = row.get('clean_name', '')
        price = row.get('price', 0)
        month = str(row.get('order_month', ''))
        if pd.isna(name):
            continue
        words = jieba.lcut(str(name))
        for w in words:
            if len(w) > 1 and w.strip():
                all_words.append(w)
                try:
                    word_price[w].append(float(price))
                except:
                    pass
                word_month[w].append(month)
    counter = Counter(all_words)
    stats = []
    for w, freq in counter.items():
        avg_price = sum(word_price[w]) / len(word_price[w]) if word_price[w] else 0
        # 最高訂購月份 = 出現次數最多的月份
        if word_month[w]:
            top_month = pd.Series(word_month[w]).value_counts().idxmax()
        else:
            top_month = ''
        stats.append({
            '詞句': w,
            '出現頻率': freq,
            'price平均值': round(avg_price, 2),
            '最高created_at訂購月份': top_month
        })
    stats_df = pd.DataFrame(stats).sort_values('出現頻率', ascending=False)
    return stats_df

# 每月統計
for i in range(1, 13):
    csv_file = f"M{i}_clean_clean.csv"
    stats_df = word_stats(csv_file)
    if stats_df is not None:
        out_csv = f"wordfreq_M{i}.csv"
        stats_df.to_csv(out_csv, index=False)
        print(f"已產生 {out_csv}")

# 整合版
stats_df = word_stats("all_months_clean_merged.csv")
if stats_df is not None:
    stats_df.to_csv("wordfreq_all_months.csv", index=False)
    print("已產生 wordfreq_all_months.csv") 