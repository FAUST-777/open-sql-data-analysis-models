# -*- coding: utf-8 -*-
import os
import re
import sys
import warnings
from typing import Dict, List, Optional, Tuple
import time

import jieba
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

warnings.filterwarnings("ignore")

# ---------- 設定 ----------
INPUT_PATH = "~/Downloads/2025_07_Raw.csv"
OUTPUT_DIR = "~/Downloads"
SUMMARY_FILENAME = "2025_07_FastML_Summary.csv"
MODEL_PATH = "~/Downloads/2025_07_fastml_model.pkl"

# 行銷/雜訊字串
MARKETING_WORDS: List[str] = [
    "大人気", "再入荷", "綿100%", "365D", "冷感", "刺しゅう", "限定", "特價", "熱賣", "人氣",
    "新款", "經典", "超值", "組合", "贈品", "折扣", "促銷", "預購", "現貨", "免運", "包郵",
    "附贈", "加購", "加價購", "送", "贈", "特惠", "熱銷", "暢銷", "新品", "推薦", "首選", "必買",
    "搶購", "下殺", "優惠", "折價", "滿額", "現折", "現省", "現金回饋",
]

REMOVE_WORDS: List[str] = [
    "pet", "petit main", "Lyc", "Lycee mine", "0627", "and D.petitmain",
    "【", "】", "[", "]", "（", "）", "(", ")", "。", "、", "，", "！", "？", "；", "：",
    "…", "—", "–", ".", ",", ":", ";", "'", '"', " ", "　", "cm", "CM",
]

# 細緻分類關鍵字庫（與二月流程一致）
CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    'Clothing': ['襪子', '襪', '鞋', '靴', '外套', '內衣', 'T恤', 'Tシャツ', 'T-shirt', 'Tee', 'T', 'tee', '長T', '短T', '包色T', '裙', 'スカート', '褲裙', '褲', '褲子', 'パンツ', '短褲', '洋裝', '連身', 'ワンピース', 'ドレス', '上衣', '短踢', '背心', '短袖', '長袖', '襯', '襯衫', '泳衣', '泳裝', '童裝'],
    'Fashion accessories': ['包', '包包', '袋', '背包', '手提包', 'バッグ', '帽', '帽子', 'キャップ', 'ハット', '圍巾', 'マフラー', '手套', 'グローブ', '髮飾', '髮帶', 'ヘアバンド', 'ヘアアクセ', '髮夾', '髮圈', '手鏈', '手鍊', '耳環', '尾戒', '戒指', '項鏈', '腳鏈', '扣綁', '髮箍', '耳釘', '眼鏡', '吊墜', '飾品', '繩', '掛繩', '吊飾', '掛飾', '鑰匙圈', '手機殼', '吉伊卡哇', '貼紙', '腰帶'],
    'Cosmetics': ['色盤', '精華液', '安瓶', '化妝水', '口紅', '唇膏', '腮紅', '粉底', '睫毛膏', '眼影', '眉筆', '遮瑕', '粉餅', '蜜粉', '卸妝', '乳液', '面膜', '護膚', '保濕', '防曬', '化妝棉', '化妝刷', '美妝蛋', '修容', '高光', '眼線', '睫毛夾', '指甲油', '美甲', '護手霜', '護唇膏', '卸甲', '去角質', '身體乳', '身體霜', '身體油', '身體乳液', '身體噴霧', '身體磨砂', '青春露', '眼霜', '光盤', '彩妝', '慕斯', '髮乳', '洗髮', '潔面乳', '護唇', '香水', 'パフューム', 'フレグランス', 'Perfume'],
    'Food': ['海苔', '餅乾', '巧克力', '牛奶', '飲料', '泡麵', '糖果', '咖啡', '茶', '果汁', '餛飩', '麵', '米', '米飯', '麵包', '蛋糕', '餃子', '湯', '醬油', '醋', '鹽', '糖', '油', '罐頭', '零食', '堅果', '燕麥', '穀物', '乳酪', '起司', '優格', '布丁', '布蕾', '冰淇淋', '雪糕', '冰棒', '果凍', '果醬', '蜂蜜', '果乾', '肉乾', '肉鬆', '肉片', '香腸', '火腿', '培根', '雞蛋', '蛋', '豆腐', '豆漿', '豆干', '豆皮', '豆花', '豆芽', '豆腐乳', '豆瓣醬', '辣椒醬', '沙茶醬', '花生醬', '芝麻醬', '番茄醬', '美乃滋', '沙拉醬', '奶油', '奶酪', '奶精', '奶粉', '奶酥', '奶黃', '奶蓋', '奶茶', '奶昔', '馬卡龍', '水餃', '鱈魚', '茶包', '海帶'],
    'Daily necessities': ['刮鬍刀', '除毛刀', '化妝棉', '保險套', '衛生紙', '洗髮精', '沐浴乳', '洗衣精', '牙膏', '牙刷', '濕紙巾', '面紙', '棉花棒', '洗手乳', '洗面乳', '洗碗精', '馬桶清潔劑', '清潔劑', '消毒液', '消毒噴霧', '消毒濕巾', '消毒紙巾', '消毒棉', '消毒棉棒', '消毒棉球', '消毒棉片', '消毒棉簽', '地墊', '傘', '毛巾', '橡皮擦', '剪刀', '布巾', '枕頭', '枕墊', '杯', '杯子', '清潔刷', '刷子', '香片'],
    'Toys': ['跳繩', '扭蛋', '盲盒', '娃娃'],
    'Medicine': ['錠', '眼藥水']
}

def detect_columns(df: pd.DataFrame) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """自動偵測 phone/email/name 欄位名稱。"""
    phone_col = None
    email_col = None
    name_col = None

    # phone
    for c in df.columns:
        lc = c.lower()
        if ("phone" in lc) or ("電話" in c) or ("手機" in c):
            phone_col = c
            break

    # email
    for c in df.columns:
        lc = c.lower()
        if ("email" in lc) or ("信箱" in c) or ("郵箱" in c):
            email_col = c
            break

    # name/title/product
    for c in df.columns:
        lc = c.lower()
        if ("name" in lc) or ("title" in lc) or ("商品" in c) or ("名稱" in c):
            name_col = c
            break

    return phone_col, email_col, name_col

def clean_text_basic(text: str) -> str:
    """清理文本並用Jieba斷詞"""
    if pd.isna(text):
        return ""
    s = str(text)

    # 去除英數
    s = re.sub(r"[A-Za-z0-9]+", "", s)
    # 去除特殊符號
    for symbol in REMOVE_WORDS:
        s = s.replace(symbol, "")
    # 去除行銷詞
    for w in MARKETING_WORDS:
        s = s.replace(w, "")
    
    # Jieba 斷詞
    words = jieba.lcut(s)
    words = [w for w in words if w.strip()]
    return " ".join(words)

def rule_based_classify(cleaned_name: str) -> str:
    """規則分類（用於弱標註訓練）"""
    if not cleaned_name.strip():
        return 'Other'

    semantic_mappings = {
        '化妝': 'Cosmetics', '保養': 'Cosmetics', '美妝': 'Cosmetics', '彩妝': 'Cosmetics', '護膚': 'Cosmetics',
        '服裝': 'Clothing', '衣服': 'Clothing', '服飾': 'Clothing',
        '配件': 'Fashion accessories', '飾品': 'Fashion accessories', '包包': 'Fashion accessories',
        '食品': 'Food', '零食': 'Food', '飲料': 'Food',
        '日用品': 'Daily necessities', '清潔': 'Daily necessities',
        '玩具': 'Toys', '遊戲': 'Toys',
        '藥品': 'Medicine', '保健': 'Medicine'
    }

    for semantic_word, category in semantic_mappings.items():
        if semantic_word in cleaned_name:
            return category

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in cleaned_name:
                return category

    return 'Other'

def safe_category_filename(category: str) -> str:
    """安全的檔案名"""
    name = category.replace(" ", "_")
    name = re.sub(r"[^0-9A-Za-z_\-]", "", name)
    return name

def main() -> None:
    start_time = time.time()
    
    if not os.path.exists(INPUT_PATH):
        print(f"找不到輸入檔案: {INPUT_PATH}")
        sys.exit(1)

    print(f"正在讀取七月資料: {INPUT_PATH}")
    df = pd.read_csv(INPUT_PATH)
    print(f"原始資料筆數: {len(df)}")
    print(f"可用欄位: {df.columns.tolist()}")

    phone_col, email_col, name_col = detect_columns(df)
    if not name_col:
        print("無法識別商品名稱欄位，請檢查CSV")
        sys.exit(1)

    print(f"使用商品名稱欄位: {name_col}")
    
    # 1. 清理與斷詞
    print("步驟1: 清理文本並用Jieba斷詞...")
    df["cleaned_name"] = df[name_col].apply(clean_text_basic)
    
    # 2. 規則分類做弱標註
    print("步驟2: 用規則分類做弱標註...")
    df["rule_label"] = df["cleaned_name"].apply(rule_based_classify)
    
    # 3. 準備訓練資料
    print("步驟3: 準備TF-IDF特徵...")
    # 使用字n-gram + 詞n-gram的混合特徵
    vectorizer = TfidfVectorizer(
        analyzer='char',  # 字級特徵
        ngram_range=(2, 4),  # 2-4字組合
        max_features=50000,  # 限制特徵數量
        min_df=2,  # 最小文檔頻率
        max_df=0.95  # 最大文檔頻率
    )
    
    # 轉換為TF-IDF特徵
    X = vectorizer.fit_transform(df["cleaned_name"])
    y = df["rule_label"]
    
    print(f"特徵維度: {X.shape}")
    print(f"類別分布: {y.value_counts()}")
    
    # 4. 訓練快速分類器
    print("步驟4: 訓練LogisticRegression分類器...")
    classifier = LogisticRegression(
        max_iter=1000,
        random_state=42,
        n_jobs=-1  # 使用所有CPU核心
    )
    
    # 分割訓練集（用於驗證）
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.1, random_state=42, stratify=y
    )
    
    classifier.fit(X_train, y_train)
    
    # 5. 評估模型
    print("步驟5: 評估模型效果...")
    y_pred = classifier.predict(X_test)
    print("\n分類報告:")
    print(classification_report(y_test, y_pred))
    
    # 6. 全量預測
    print("步驟6: 全量預測...")
    df["ml_label"] = classifier.predict(X)
    df["ml_confidence"] = np.max(classifier.predict_proba(X), axis=1)
    
    # 7. 輸出分類結果
    print("步驟7: 輸出分類檔案...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 統計
    counts: Dict[str, int] = {}
    for category in sorted(set(df["ml_label"].tolist())):
        sub = df[df["ml_label"] == category].copy()
        counts[category] = len(sub)
        cat_name = safe_category_filename(category)
        out_path = os.path.join(OUTPUT_DIR, f"2025_07_FastML_{cat_name}.csv")
        sub.to_csv(out_path, index=False, encoding="utf-8-sig")
        print(f"輸出: {out_path} 共 {len(sub)} 筆")
    
    # 8. 產生總表
    summary_rows = sorted(counts.items(), key=lambda x: x[0])
    total = sum(c for _, c in summary_rows)
    summary_df = pd.DataFrame(
        {"Category": [k for k, _ in summary_rows], "Count": [v for _, v in summary_rows]}
    )
    summary_df.loc[len(summary_df.index)] = ["TOTAL", total]
    summary_path = os.path.join(OUTPUT_DIR, SUMMARY_FILENAME)
    summary_df.to_csv(summary_path, index=False, encoding="utf-8-sig")
    
    # 9. 保存模型
    model_data = {
        'vectorizer': vectorizer,
        'classifier': classifier,
        'categories': sorted(set(df["ml_label"].tolist()))
    }
    joblib.dump(model_data, MODEL_PATH)
    
    # 10. 輸出完整處理結果
    processed_path = os.path.join(OUTPUT_DIR, "2025_07_FastML_processed.csv")
    df.to_csv(processed_path, index=False, encoding="utf-8-sig")
    
    elapsed_time = time.time() - start_time
    print(f"\n=== 處理完成 ===")
    print(f"已輸出總表: {summary_path}，總筆數 {total}")
    print(f"已輸出完整處理結果: {processed_path}")
    print(f"已保存模型: {MODEL_PATH}")
    print(f"總耗時: {elapsed_time:.2f} 秒")
    print(f"平均速度: {len(df)/elapsed_time:.0f} 筆/秒")

if __name__ == "__main__":
    main()

