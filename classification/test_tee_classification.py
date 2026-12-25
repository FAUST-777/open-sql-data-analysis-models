# -*- coding: utf-8 -*-
"""
測試TEE分類修復的腳本
"""
import pandas as pd
import jieba
import re
from meta_interest_categories import META_INTEREST_CATEGORIES

# 關鍵字對應Meta興趣分類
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

# 清理商品名稱
def clean_product_name(name):
    name = str(name)
    # 去除符號、數字、英文、行銷詞
    name = re.sub(r"[\[\]【】（）()\-—_．.。・,，。！!？?、:：;；\"'\s]", "", name)
    name = re.sub(r"[0-9a-zA-Z]+", "", name)
    return name

# 修復後的分類函數
def match_meta_interest_fixed(name):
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

# 原始的分類函數（有問題的版本）
def match_meta_interest_original(name):
    name = str(name)
    words = list(jieba.cut(name))
    # 先用關鍵字對應
    for keywords, meta in KEYWORD_TO_META:
        for kw in keywords:
            if kw in name or any(kw in w for w in words):
                return meta
    # 再用Meta原始分類
    for category in META_INTEREST_CATEGORIES:
        if category.lower() in name.lower():
            return category
        for word in words:
            if category.lower() in word.lower() or word.lower() in category.lower():
                return category
    return "Other"

# 測試案例
test_cases = [
    "兔子TEE",
    "可愛T恤",
    "Hello Kitty T-shirt",
    "迪士尼Tee",
    "運動褲",
    "Nike Shoes",
    "卡通帽子",
    "Hello Kitty包包"
]

print("=== TEE分類修復測試 ===")
print(f"{'商品名稱':<15} {'原始分類':<15} {'修復後分類':<15} {'jieba斷詞':<20}")
print("-" * 70)

for product_name in test_cases:
    # 原始方法
    original_result = match_meta_interest_original(product_name)
    
    # 修復後方法
    fixed_result = match_meta_interest_fixed(product_name)
    
    # jieba斷詞結果
    jieba_words = list(jieba.cut(product_name))
    
    print(f"{product_name:<15} {original_result:<15} {fixed_result:<15} {str(jieba_words):<20}")

print("\n=== 詳細分析 ===")
for product_name in test_cases:
    print(f"\n商品名稱: {product_name}")
    print(f"jieba斷詞: {list(jieba.cut(product_name))}")
    print(f"清理後: {clean_product_name(product_name)}")
    print(f"清理後斷詞: {list(jieba.cut(clean_product_name(product_name)))}")
    print(f"原始分類: {match_meta_interest_original(product_name)}")
    print(f"修復後分類: {match_meta_interest_fixed(product_name)}")

