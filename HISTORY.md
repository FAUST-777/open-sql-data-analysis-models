# 開發歷程：sql-data-analysis-models

> 從「商品名稱太亂沒辦法 Meta 廣告投放」開始，迭代出規則式 + BERT 混合的分類管線

---

## 📌 一句話總結
公司每月上千個商品名稱（中日混合 + 行銷詞 + 表情符號），需要分到 Meta 廣告平台的 8 個興趣大類。從**純關鍵字 matching** 起步，慢慢補上 **權重規則 → BERT embedding → 月度文字雲** 等模組，迭代了 12 個月的月度報表。

---

## 🎯 最初需求

業務情境：
- 公司 KOL 帶貨多個供應商商品
- 每月有 800~1000 個新商品要上 FB 廣告
- 商品名稱 = 「**大人気 再入荷【限定】白色棉100% Tシャツ ✨**」這種混亂格式
- Meta 廣告投放要選「興趣標籤」（Clothing / Cosmetics / Food / ...）
- 不可能人工分類 1000 個商品 → 要自動化

---

## 🛤️ 演算法演進

### 階段 1: 純規則式 (V1)
**第一版 `process_january_data.py`**：
- 寫死關鍵字字典 `CATEGORY_KEYWORDS`
- 商品名 contains 關鍵字 → 歸到該類別
- 命中多個類別 → 隨便取第一個

**問題**：「卡通 T 恤」會同時命中 `Entertainment`（卡通）和 `Clothing`（T 恤），分類結果不穩定。

---

### 階段 2: 規則式 + 雜訊清理 (V2)
**做了什麼**：
- 加 `MARKETING_WORDS` 雜訊詞庫：去掉「大人気/再入荷/熱賣/特價/組合/贈品...」
- 加 `REMOVE_WORDS`：去掉特殊符號 `【】（）` 等
- 用 `re.sub` 去掉英數字
- 用 `jieba.lcut` 中文斷詞

**問題**：jieba 對日文 + 中文混合斷得不夠好，「Tシャツ」會被當作未知詞。

---

### 階段 3: 權重規則表 (V3)
**問題**：多分類命中時的決策邏輯化

寫了 `product_classification_rules.md` 制定權重規則：
- **功能 > 裝飾**：實用包包 > 裝飾貼紙
- **主要用途 > 次要用途**：T 恤（穿的）> 食物（圖案）
- **實體 > 虛擬**

每個類別有權重分數（Clothing=100, Food=50, Other=10），命中多個時取最高權重的。

**範例**：「兔子餅乾 T 恤」會分到 `Clothing`（100）而不是 `Food`（50）

---

### 階段 4: BERT Embedding 兜底 (V4)
**問題**：完全沒命中任何關鍵字的怎麼辦？（例：「ピンク」、「韓系小資女必備」）

引入 `bert-base-chinese`：
1. 算每個類別的「代表商品名稱」embedding 中心
2. 對未分類商品算 embedding
3. 用 cosine similarity 找最近的類別中心

```python
from transformers import BertTokenizer, BertModel
import torch
from sklearn.metrics.pairwise import cosine_similarity
```

**結果**：未命中率從 ~20% 降到 ~5%。

---

### 階段 5: Fast ML 路線（並行嘗試）
**問題**：BERT 太慢，每月跑要 30 分鐘

`process_january_fast_ml.py` / `process_july_fast_ml.py`：用 sklearn 的 TF-IDF + LinearSVC 取代 BERT
- 同樣的 80%+ 準確度
- 速度快 10 倍
- 但需要先標 500 筆訓練資料

**最後選擇**：規則式 + BERT 兜底（main），Fast ML 作為快速估算（plan B）

---

### 階段 6: 月度對比 + Wordcloud
從第 5 個月開始補上：

**`compare_feb_jan_data.py`**：對比兩個月新出現的商品名稱、消失的商品名稱、類別占比變化

**`wordcloud_jieba_monthly.py`**：每月跑商品名稱文字雲，找出當月「熱詞」
- jieba 自訂詞庫
- 過濾 stopwords
- matplotlib + wordcloud lib

**`wordfreq_stats_monthly.py`**：詞頻 ranking，前 50 名匯出 Excel 給行銷團隊看

---

### 階段 7: 月度資料切割（處理大檔）
每月原始 CSV 約 100 萬筆 row × 30+ 欄位（壓縮前 50MB+），單檔太大：

**`split_csv_by_chunk.py`**：按 chunk 切成 100 萬 / 50 萬筆
**`filter_and_split_by_meta_interest.py`**：依分類結果切成多個 CSV 給不同行銷團隊
**`refine_all_meta_item_parts.py`**：分檔後再合併 / 去重

---

## 💡 關鍵決策回顧

| 時間 | 決策 | 為什麼 |
|---|---|---|
| 2025-05 | 第 1 版純關鍵字 | 快速 prototype |
| 2025-06 | 加雜訊詞庫 | 「大人気」之類嚴重干擾 |
| 2025-07 | 加權重規則 | 多命中決策需要 |
| 2025-08 | 引入 BERT | 兜底未命中 |
| 2025-08 | Fast ML 平行嘗試 | BERT 太慢 |
| 2025-10 | 加月度對比 + 文字雲 | 行銷團隊要月報 |
| 2025-12 | 12 個月完整跑完 | M1 ~ M12 都歸檔 |

---

## 🧯 踩坑 Top 8

1. **jieba 對中日混合斷詞差** — 要自訂詞庫補日文常用詞
2. **CSV encoding** — 多檔混合，有 UTF-8 / Big5 / Shift-JIS，要先偵測再讀
3. **行銷詞會污染分類** — 一定要先 strip 行銷詞再 match
4. **「贈品」這種詞要看上下文** — 不是真的「禮品類別」
5. **BERT 載入很慢** — 用 `torch.no_grad()` 跑 inference 才不會吃光記憶體
6. **多命中怎麼選類別** — 必須有明文規則（→ `product_classification_rules.md`）
7. **Hardcoded 路徑** — 跨機器跑會壞，但每月手動跑沒急著抽出來
8. **CSV 太大 pandas 吃記憶體** — `pd.read_csv(chunksize=...)` 分批讀

---

## 📚 完整對話索引

- 多數對話來自 IDE 內部協助 (Cursor 在 OP_item_data/ 工作目錄)
- 歷史月份報表結果已歸檔，未上傳 GitHub（業務資料）

---

## 🚧 未完成 / 未來想做

- [ ] 把 hardcoded 路徑改成 CLI argparse
- [ ] 寫 `requirements.txt` + `pyproject.toml`
- [ ] 把分類規則包成 yaml 配置（非寫死在 Python）
- [ ] 加 unit tests
- [ ] 訓練 LinearSVC 替代 BERT（已有大量標註資料）
- [ ] 加 LLM 兜底（GPT-4o-mini 處理邊緣 case）
- [ ] 從 SQL 直接讀（不用先匯出 CSV）
- [ ] 整合到 marketing-insights-pipeline，每月跑完自動寫進 Google Sheet
- [ ] 分類結果 dashboard（Streamlit / Gradio）

---

## 📊 業務資料注意事項

**沒有上傳的東西**（保留在本地 `~/OP_item_data/`）：
- `M1.csv` ~ `M12.csv`（原始月度資料）
- `M*_clean_clean.csv`（清理後資料）
- `2024_all_wordcloud.png`（文字雲輸出）
- `meta_item_parts_*` 系列檔案
- 任何包含實際商品名稱或供應商資訊的 CSV

這些都是公司業務敏感資料，不應出現在 GitHub。
