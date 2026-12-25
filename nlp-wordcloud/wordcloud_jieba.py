import pandas as pd
import jieba
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os

# 讀取合併後的檔案
csv_file = "all_months_clean_merged.csv"
df = pd.read_csv(csv_file)

# 對 clean_name 欄位斷詞
all_words = []
for name in df['clean_name'].dropna():
    words = jieba.lcut(name)
    all_words.extend(words)

# 統計詞頻，過濾掉單字、空字、無意義詞
filtered = {w: c for w, c in Counter(all_words).items() if len(w) > 1 and w.strip()}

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

# 產生詞雲
wc = WordCloud(font_path=font_path, width=800, height=400, background_color="white")
wc.generate_from_frequencies(filtered)

# 儲存圖片
wc.to_file("wordcloud.png")
print("已產生詞雲圖片 wordcloud.png")

# 顯示圖片
plt.figure(figsize=(12, 6))
plt.imshow(wc, interpolation="bilinear")
plt.axis("off")
plt.show() 