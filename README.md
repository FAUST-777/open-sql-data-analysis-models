# sql-data-analysis-models

> 商品名稱 → Meta Interest 分類管線：NLP + BERT + 規則式混合分類，月度演算法分析

## 🎯 用途

公司每月有大量商品名稱（KOL 帶貨的供應商商品），需要：
1. **清理商品名稱**（去行銷詞、去符號、去英數）
2. **分類到 Meta 興趣標籤**（Clothing / Cosmetics / Food / ...）以利後續 FB 廣告投放
3. **跑月度分析報表**（M1 ~ M12 對比、文字雲、Meta interest 統計）

這個 repo 就是「**從 SQL 撈出的商品資料 → 分類 / NLP / 模型分析 → 月度報表**」的完整工具集。

## 🗂️ 結構

```
sql-data-analysis-models/
├── classification/              # 商品分類核心
│   ├── advanced_product_classification_pipeline.py  ⭐ 主管線
│   ├── improved_classification_system.py
│   ├── product_name_to_meta_interest.py
│   ├── meta_interest_categories.py             # Meta 興趣標籤定義
│   ├── bert_cluster_names.py                   # BERT 名稱聚類
│   └── test_tee_classification.py              # 邊界 case 測試
├── nlp-wordcloud/               # NLP 文字分析
│   ├── wordcloud_jieba.py
│   ├── wordcloud_jieba_monthly.py              # 月度文字雲
│   ├── wordfreq_stats_monthly.py
│   └── create_jieba_only_sample.py
├── data-pipeline/               # ETL / Clean / 月度處理
│   ├── process_january_data.py                 # 月度資料處理範例
│   ├── process_february_data.py
│   ├── process_meta_interest.py
│   ├── process_january_fast_ml.py              # Fast ML 路徑
│   ├── process_july_fast_ml.py
│   ├── clean_name_utils.py                     # 共用清理函式
│   ├── batch_clean_names.py
│   ├── merge_all_clean.py
│   ├── compare_feb_jan_data.py                 # 跨月份對比
│   ├── split_csv_by_chunk.py                   # 大檔分割工具
│   └── ...                                     # 共 21 個資料處理腳本
├── visualization/               # 統計圖
│   ├── plot_meta_interest_stats.py
│   ├── plot_meta_interest_stats_parts.py
│   └── plot_meta_interest_stats_MKT_parts.py
└── docs/
    ├── product_classification_rules.md         ⭐ 分類規則文件
    └── GOOGLE_SHEETS_BLANK_COUNT.md
```

## 🚀 主管線：`advanced_product_classification_pipeline.py`

```
讀 CSV (商品名稱)
    ↓
Clean: 去英數、去行銷詞、去符號
    ↓
jieba 斷詞
    ↓
規則式關鍵字 matching (CATEGORY_KEYWORDS)
    ↓
若多分類命中 → 按 product_classification_rules.md 的權重決定
    ↓
若都沒命中 → BERT embedding + cosine similarity 找最近的類別中心
    ↓
輸出：商品名稱 + 預測類別 + Meta interest 標籤
```

## 📊 分類體系

7 個主類別（從 `product_classification_rules.md`）：

| 類別 | 權重 | 範例關鍵字 |
|---|---|---|
| Clothing | 100 | 襪子 / T恤 / 洋裝 / 泳衣 |
| Fashion accessories | 90 | 包包 / 帽子 / 髮飾 / 耳環 |
| Entertainment | 80 | 卡通 IP 商品 |
| Toys | 70 | 跳繩 / 扭蛋 / 盲盒 / 娃娃 |
| Cosmetics | 60 | 口紅 / 精華液 / 卸妝 |
| Food | 50 | 餅乾 / 巧克力 / 咖啡 |
| Daily necessities | 40 | 牙膏 / 沐浴乳 / 馬桶清潔劑 |
| Medicine | 30 | 錠 / 眼藥水 |
| Other | 10 | 預設兜底 |

## 🚀 使用方式

```bash
pip install pandas jieba transformers torch scikit-learn matplotlib wordcloud

# 跑某月分類
python classification/advanced_product_classification_pipeline.py

# 跑月度 wordcloud
python nlp-wordcloud/wordcloud_jieba_monthly.py

# 跨月對比
python data-pipeline/compare_feb_jan_data.py
```

> ⚠️ 程式碼裡有些 hardcode 的本機路徑（如 `~/Downloads/...`），請依環境修改。

## 📜 開發歷程

完整的演算法選型、雜訊詞庫累積、月度迭代 → 看 [HISTORY.md](./HISTORY.md)

## 🔗 相關專案

- [`sql-data-extraction-tools`](https://github.com/FAUST-777/data-extraction-tools) — 上游 SQL 資料來源
- [`marketing-insights-pipeline`](https://github.com/FAUST-777/marketing-insights-pipeline) — 報表寫進 Google Sheet
