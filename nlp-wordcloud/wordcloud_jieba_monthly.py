import pandas as pd
import jieba
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os

# 嘗試尋找常見中文字體
font_paths = [
    '/System/Library/Fonts/PingFang.ttc',  # macOS
    '/Library/Fonts/Arial Unicode.ttf',     # macOS
    '/System/Library/Fonts/STHeiti Medium.ttc', # macOS
    'msjh.ttc',                            # Windows
    '/usr/share/fonts/truetype/arphic/ukai.ttc', # Linux
]
font_path = None
for fp in font_paths:
    if os.path.exists(fp):
        font_path = fp
        break
if font_path is None:
    raise RuntimeError('找不到合適的中文字體，請手動指定 font_path')

# 針對每個月份檔案產生詞雲
for i in range(1, 13):
    csv_file = f"M{i}_clean_clean.csv"
    if not os.path.exists(csv_file):
        print(f"找不到 {csv_file}，略過...")
        continue
    df = pd.read_csv(csv_file)
    all_words = []
    for name in df['clean_name'].dropna():
        words = jieba.lcut(name)
        all_words.extend(words)
    filtered = {w: c for w, c in Counter(all_words).items() if len(w) > 1 and w.strip()}
    wc = WordCloud(font_path=font_path, width=800, height=400, background_color="white")
    wc.generate_from_frequencies(filtered)
    out_img = f"wordcloud_M{i}.png"
    wc.to_file(out_img)
    print(f"已產生詞雲圖片 {out_img}") 