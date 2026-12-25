# -*- coding: utf-8 -*-
import pandas as pd
import jieba
import re
from meta_interest_categories import META_INTEREST_CATEGORIES

# 1. 讀取原始CSV
input_path = "~/Downloads/2025_06_Meta_item.csv"
df = pd.read_csv(input_path)

# 2. 商品名稱清理與斷詞
MARKETING_WORDS = [
    "大人気", "再入荷", "綿100%", "365D", "冷感", "刺しゅう", "限定", "特價", "熱賣", "人氣", "新款", "經典", "超值", "組合", "贈品", "折扣", "促銷", "預購", "現貨", "免運", "包郵", "附贈", "加購", "加價購", "送", "贈", "特惠", "超值", "熱銷", "暢銷", "新品", "推薦", "首選", "必買", "搶購", "下殺", "優惠", "折價", "折扣", "滿額", "現折", "現省", "現金回饋", "超殺", "超划算", "超優惠", "超便宜", "超低價", "超值組", "超值包", "超值組合", "超值優惠", "超值特惠", "超值折扣", "超值現折", "超值現省", "超值現金回饋"
]

# 3. 精練商品名稱
REMOVE_WORDS = [
    "pet", "petit main", "Lyc", "Lycee mine", "0627", "and D.petitmain", "【", "】", "[", "]", "（", "）", "(", ")", "。", ".", "・", ",", "，", "！", "!", "？", "?", "、", ":", "：", ";", "；", "'", '"', "'", " ", "　", "cm", "CM", "cm'", "'cm", "'"
]

# 4. 關鍵字對應Meta興趣分類（優化）
KEYWORD_TO_META = [
    (['T恤', 'Tシャツ', 'T-shirt', 'Tee', '半袖', '長袖', 'ワイド半T'], 'Clothing'),
    (['褲', 'パンツ', 'Pants', '短褲', '長褲', 'スカート', '裙'], 'Clothing'),
    (['襪', 'ソックス', 'Socks'], 'Clothing'),
    (['帽', 'キャップ', '帽子', 'Beani', 'ハット'], 'Fashion accessories'),
    (['鞋', 'サンダル', 'Shoes', '靴'], 'Fashion accessories'),
    (['包', 'バッグ', '包包'], 'Fashion accessories'),
    (['泳', 'スイム', '泳裝', '水着', 'Swim'], 'Clothing'),
    (['童裝', '子供服', 'Kids', 'GIRLS', 'BOYS', '女童', '男童'], 'Clothing'),
    (['配件', 'アクセサリー', 'Accessory'], 'Fashion accessories'),
    (['Sanrio', 'サンリオ', 'Disney', 'ディズニー', 'Princess', 'プリンセス'], 'Entertainment'),
    (['上衣', 'トップス'], 'Clothing'),
    (['下著', 'ボトムス'], 'Clothing'),
    (['連身', 'ワンピース', '連衣裙'], 'Clothing'),
]

# 5. 清理商品名稱

def clean_product_name(name):
    name = str(name)
    # 去除符號、數字、英文、行銷詞
    name = re.sub(r"[\[\]【】（）()\-—_．.。・,，。！!？?、:：;；\"'\s]", "", name)
    name = re.sub(r"[0-9a-zA-Z]+", "", name)
    for word in MARKETING_WORDS:
        name = name.replace(word, "")
    return name

# 6. 精練item名稱

def extract_item_name(name):
    name = str(name)
    # 去除常見無意義字詞
    for word in MARKETING_WORDS + REMOVE_WORDS:
        name = name.replace(word, "")
    # 去除數字、特殊符號
    name = re.sub(r"[0-9]+", "", name)
    name = re.sub(r"[\[\]【】（）()\-—_．.。・,，。！!？?、:：;；\"'\s]", "", name)
    return name.strip()

# 7. 優化比對Meta興趣分類

def match_meta_interest(name):
    name = str(name)
    original_name = name  # 保留原始名稱用於英文關鍵字匹配
    
    # 先檢查原始名稱中的英文關鍵字（在清理前）
    for keywords, meta in KEYWORD_TO_META:
        for kw in keywords:
            if kw in original_name:
                return meta
    
    # 清理名稱用於中文關鍵字匹配
    cleaned_name = clean_product_name(name)
    words = list(jieba.cut(cleaned_name))
    
    # 用清理後的名稱和斷詞結果進行關鍵字對應
    for keywords, meta in KEYWORD_TO_META:
        for kw in keywords:
            if kw in cleaned_name or any(kw in w for w in words):
                return meta
    
    # 再用Meta原始分類
    for category in META_INTEREST_CATEGORIES:
        if category.lower() in original_name.lower():
            return category
        for word in words:
            if category.lower() in word.lower() or word.lower() in category.lower():
                return category
    return "Other"

# 8. 處理所有商品名稱
if "product_name" in df.columns:
    name_col = "product_name"
else:
    name_col = "name"

df["meta_interest"] = df[name_col].apply(lambda x: match_meta_interest(clean_product_name(x)))
df["item"] = df[name_col].apply(lambda x: extract_item_name(x))

# 9. 輸出新CSV
output_path = "~/Downloads/2025_06_Meta_item.csv"
df.to_csv(output_path, index=False)

print(f"已更新: {output_path}") 