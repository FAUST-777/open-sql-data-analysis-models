# -*- coding: utf-8 -*-
"""
改進的商品分類系統 - 基於權重規則
"""
import pandas as pd
import jieba
import re
from meta_interest_categories import META_INTEREST_CATEGORIES

# 分類權重分數
CATEGORY_WEIGHTS = {
    'Clothing': 100,
    'Fashion accessories': 90,
    'Entertainment': 80,
    'Toys': 70,
    'Cosmetics': 60,
    'Food': 50,
    'Daily necessities': 40,
    'Medicine': 30,
    'Other': 10
}

# 關鍵字權重對應（關鍵字 -> 分類 -> 權重分數）
KEYWORD_WEIGHTS = {
    # 服裝類別 - 最高權重
    'T恤': ('Clothing', 100),
    'Tシャツ': ('Clothing', 100),
    'T-shirt': ('Clothing', 100),
    'Tee': ('Clothing', 100),
    '半袖': ('Clothing', 100),
    '長袖': ('Clothing', 100),
    'ワイド半T': ('Clothing', 100),
    '褲': ('Clothing', 100),
    'パンツ': ('Clothing', 100),
    'Pants': ('Clothing', 100),
    '短褲': ('Clothing', 100),
    '長褲': ('Clothing', 100),
    'スカート': ('Clothing', 100),
    '裙': ('Clothing', 100),
    '襪': ('Clothing', 100),
    'ソックス': ('Clothing', 100),
    'Socks': ('Clothing', 100),
    '泳': ('Clothing', 100),
    'スイム': ('Clothing', 100),
    '泳裝': ('Clothing', 100),
    '水着': ('Clothing', 100),
    'Swim': ('Clothing', 100),
    '童裝': ('Clothing', 100),
    '子供服': ('Clothing', 100),
    'Kids': ('Clothing', 100),
    'GIRLS': ('Clothing', 100),
    'BOYS': ('Clothing', 100),
    '女童': ('Clothing', 100),
    '男童': ('Clothing', 100),
    '上衣': ('Clothing', 100),
    'トップス': ('Clothing', 100),
    '下著': ('Clothing', 100),
    'ボトムス': ('Clothing', 100),
    '連身': ('Clothing', 100),
    'ワンピース': ('Clothing', 100),
    '連衣裙': ('Clothing', 100),
    
    # 時尚配件 - 次高權重
    '帽': ('Fashion accessories', 90),
    'キャップ': ('Fashion accessories', 90),
    '帽子': ('Fashion accessories', 90),
    'Beani': ('Fashion accessories', 90),
    'ハット': ('Fashion accessories', 90),
    '鞋': ('Fashion accessories', 90),
    'サンダル': ('Fashion accessories', 90),
    'Shoes': ('Fashion accessories', 90),
    '靴': ('Fashion accessories', 90),
    '包': ('Fashion accessories', 90),
    'バッグ': ('Fashion accessories', 90),
    '包包': ('Fashion accessories', 90),
    '配件': ('Fashion accessories', 90),
    'アクセサリー': ('Fashion accessories', 90),
    'Accessory': ('Fashion accessories', 90),
    
    # 娛樂品牌 - 特殊權重
    'Sanrio': ('Entertainment', 80),
    'サンリオ': ('Entertainment', 80),
    'Disney': ('Entertainment', 80),
    'ディズニー': ('Entertainment', 80),
    'Princess': ('Entertainment', 80),
    'プリンセス': ('Entertainment', 80),
    'Hello Kitty': ('Entertainment', 80),
    'hello kitty': ('Entertainment', 80),
    'HELLO KITTY': ('Entertainment', 80),
    
    # 玩具類別
    '跳繩': ('Toys', 70),
    '扭蛋': ('Toys', 70),
    '盲盒': ('Toys', 70),
    '娃娃': ('Toys', 70),
    
    # 化妝品類別
    '色盤': ('Cosmetics', 60),
    '精華液': ('Cosmetics', 60),
    '安瓶': ('Cosmetics', 60),
    '化妝水': ('Cosmetics', 60),
    '口紅': ('Cosmetics', 60),
    '唇膏': ('Cosmetics', 60),
    '腮紅': ('Cosmetics', 60),
    '粉底': ('Cosmetics', 60),
    '睫毛膏': ('Cosmetics', 60),
    '眼影': ('Cosmetics', 60),
    '眉筆': ('Cosmetics', 60),
    '遮瑕': ('Cosmetics', 60),
    '粉餅': ('Cosmetics', 60),
    '蜜粉': ('Cosmetics', 60),
    '卸妝': ('Cosmetics', 60),
    '乳液': ('Cosmetics', 60),
    '面膜': ('Cosmetics', 60),
    '護膚': ('Cosmetics', 60),
    '保濕': ('Cosmetics', 60),
    '防曬': ('Cosmetics', 60),
    '化妝棉': ('Cosmetics', 60),
    '化妝刷': ('Cosmetics', 60),
    '美妝蛋': ('Cosmetics', 60),
    '修容': ('Cosmetics', 60),
    '高光': ('Cosmetics', 60),
    '眼線': ('Cosmetics', 60),
    '睫毛夾': ('Cosmetics', 60),
    '指甲油': ('Cosmetics', 60),
    '美甲': ('Cosmetics', 60),
    '護手霜': ('Cosmetics', 60),
    '護唇膏': ('Cosmetics', 60),
    '卸甲': ('Cosmetics', 60),
    '去角質': ('Cosmetics', 60),
    '身體乳': ('Cosmetics', 60),
    '身體霜': ('Cosmetics', 60),
    '身體油': ('Cosmetics', 60),
    '身體乳液': ('Cosmetics', 60),
    '身體噴霧': ('Cosmetics', 60),
    '身體磨砂': ('Cosmetics', 60),
    '青春露': ('Cosmetics', 60),
    '眼霜': ('Cosmetics', 60),
    '光盤': ('Cosmetics', 60),
    '彩妝': ('Cosmetics', 60),
    '慕斯': ('Cosmetics', 60),
    '髮乳': ('Cosmetics', 60),
    '洗髮': ('Cosmetics', 60),
    '潔面乳': ('Cosmetics', 60),
    '護唇': ('Cosmetics', 60),
    '香水': ('Cosmetics', 60),
    'パフューム': ('Cosmetics', 60),
    'フレグランス': ('Cosmetics', 60),
    'Perfume': ('Cosmetics', 60),
    
    # 食物類別
    '海苔': ('Food', 50),
    '餅乾': ('Food', 50),
    '巧克力': ('Food', 50),
    '牛奶': ('Food', 50),
    '飲料': ('Food', 50),
    '泡麵': ('Food', 50),
    '糖果': ('Food', 50),
    '咖啡': ('Food', 50),
    '茶': ('Food', 50),
    '果汁': ('Food', 50),
    '餛飩': ('Food', 50),
    '麵': ('Food', 50),
    '米': ('Food', 50),
    '米飯': ('Food', 50),
    '麵包': ('Food', 50),
    '蛋糕': ('Food', 50),
    '餃子': ('Food', 50),
    '湯': ('Food', 50),
    '醬油': ('Food', 50),
    '醋': ('Food', 50),
    '鹽': ('Food', 50),
    '糖': ('Food', 50),
    '油': ('Food', 50),
    '罐頭': ('Food', 50),
    '零食': ('Food', 50),
    '堅果': ('Food', 50),
    '燕麥': ('Food', 50),
    '穀物': ('Food', 50),
    '乳酪': ('Food', 50),
    '起司': ('Food', 50),
    '優格': ('Food', 50),
    '布丁': ('Food', 50),
    '布蕾': ('Food', 50),
    '冰淇淋': ('Food', 50),
    '雪糕': ('Food', 50),
    '冰棒': ('Food', 50),
    '果凍': ('Food', 50),
    '果醬': ('Food', 50),
    '蜂蜜': ('Food', 50),
    '果乾': ('Food', 50),
    '肉乾': ('Food', 50),
    '肉鬆': ('Food', 50),
    '肉片': ('Food', 50),
    '香腸': ('Food', 50),
    '火腿': ('Food', 50),
    '培根': ('Food', 50),
    '雞蛋': ('Food', 50),
    '蛋': ('Food', 50),
    '豆腐': ('Food', 50),
    '豆漿': ('Food', 50),
    '豆干': ('Food', 50),
    '豆皮': ('Food', 50),
    '豆花': ('Food', 50),
    '豆芽': ('Food', 50),
    '豆腐乳': ('Food', 50),
    '豆瓣醬': ('Food', 50),
    '辣椒醬': ('Food', 50),
    '沙茶醬': ('Food', 50),
    '花生醬': ('Food', 50),
    '芝麻醬': ('Food', 50),
    '番茄醬': ('Food', 50),
    '美乃滋': ('Food', 50),
    '沙拉醬': ('Food', 50),
    '奶油': ('Food', 50),
    '奶酪': ('Food', 50),
    '奶精': ('Food', 50),
    '奶粉': ('Food', 50),
    '奶酥': ('Food', 50),
    '奶黃': ('Food', 50),
    '奶蓋': ('Food', 50),
    '奶茶': ('Food', 50),
    '奶昔': ('Food', 50),
    '馬卡龍': ('Food', 50),
    '水餃': ('Food', 50),
    '鱈魚': ('Food', 50),
    '茶包': ('Food', 50),
    '海帶': ('Food', 50),
    
    # 日用品類別
    '刮鬍刀': ('Daily necessities', 40),
    '除毛刀': ('Daily necessities', 40),
    '保險套': ('Daily necessities', 40),
    '衛生紙': ('Daily necessities', 40),
    '洗髮精': ('Daily necessities', 40),
    '沐浴乳': ('Daily necessities', 40),
    '洗衣精': ('Daily necessities', 40),
    '牙膏': ('Daily necessities', 40),
    '牙刷': ('Daily necessities', 40),
    '濕紙巾': ('Daily necessities', 40),
    '面紙': ('Daily necessities', 40),
    '棉花棒': ('Daily necessities', 40),
    '洗手乳': ('Daily necessities', 40),
    '洗面乳': ('Daily necessities', 40),
    '洗碗精': ('Daily necessities', 40),
    '馬桶清潔劑': ('Daily necessities', 40),
    '清潔劑': ('Daily necessities', 40),
    '消毒液': ('Daily necessities', 40),
    '消毒噴霧': ('Daily necessities', 40),
    '消毒濕巾': ('Daily necessities', 40),
    '消毒紙巾': ('Daily necessities', 40),
    '消毒棉': ('Daily necessities', 40),
    '消毒棉棒': ('Daily necessities', 40),
    '消毒棉球': ('Daily necessities', 40),
    '消毒棉片': ('Daily necessities', 40),
    '消毒棉簽': ('Daily necessities', 40),
    '地墊': ('Daily necessities', 40),
    '傘': ('Daily necessities', 40),
    '毛巾': ('Daily necessities', 40),
    '橡皮擦': ('Daily necessities', 40),
    '剪刀': ('Daily necessities', 40),
    '布巾': ('Daily necessities', 40),
    '枕頭': ('Daily necessities', 40),
    '枕墊': ('Daily necessities', 40),
    '杯': ('Daily necessities', 40),
    '杯子': ('Daily necessities', 40),
    '清潔刷': ('Daily necessities', 40),
    '刷子': ('Daily necessities', 40),
    '香片': ('Daily necessities', 40),
    
    # 藥品類別
    '錠': ('Medicine', 30),
    '眼藥水': ('Medicine', 30),
}

# 特殊規則：品牌覆蓋
BRAND_OVERRIDE = {
    'Hello Kitty': 'Entertainment',
    'hello kitty': 'Entertainment',
    'HELLO KITTY': 'Entertainment',
    'Sanrio': 'Entertainment',
    'Disney': 'Entertainment',
    'Disney': 'Entertainment',
}

def clean_product_name(name):
    """清理商品名稱"""
    name = str(name)
    # 去除符號、數字、行銷詞
    name = re.sub(r"[\[\]【】（）()\-—_．.。・,，。！!？?、:：;；\"'\s]", "", name)
    return name

def classify_with_weight_system(product_name):
    """基於權重系統的分類"""
    product_name = str(product_name)
    original_name = product_name
    
    # 1. 檢查品牌覆蓋規則
    for brand, category in BRAND_OVERRIDE.items():
        if brand in original_name:
            return category
    
    # 2. 計算權重分數
    category_scores = {}
    
    # 檢查原始名稱中的關鍵字
    for keyword, (category, weight) in KEYWORD_WEIGHTS.items():
        if keyword in original_name:
            category_scores[category] = category_scores.get(category, 0) + weight
    
    # 檢查清理後名稱中的關鍵字
    cleaned_name = clean_product_name(product_name)
    words = list(jieba.cut(cleaned_name))
    
    for keyword, (category, weight) in KEYWORD_WEIGHTS.items():
        if keyword in cleaned_name or any(keyword in w for w in words):
            category_scores[category] = category_scores.get(category, 0) + weight
    
    # 3. 返回權重最高的分類
    if category_scores:
        return max(category_scores, key=category_scores.get)
    else:
        return "Other"

def test_classification_system():
    """測試分類系統"""
    test_cases = [
        "兔子TEE",
        "Hello Kitty T恤",
        "迪士尼包包",
        "卡通帽子",
        "可愛T恤",
        "Hello Kitty T-shirt",
        "運動褲",
        "Nike Shoes",
        "Hello Kitty包包",
        "兔子餅乾",
        "卡通娃娃",
        "美妝T恤"
    ]
    
    print("=== 改進的分類系統測試 ===")
    print(f"{'商品名稱':<20} {'分類結果':<20} {'權重分數':<10}")
    print("-" * 60)
    
    for product_name in test_cases:
        result = classify_with_weight_system(product_name)
        
        # 計算權重分數
        category_scores = {}
        for keyword, (category, weight) in KEYWORD_WEIGHTS.items():
            if keyword in product_name:
                category_scores[category] = category_scores.get(category, 0) + weight
        
        max_score = max(category_scores.values()) if category_scores else 0
        
        print(f"{product_name:<20} {result:<20} {max_score:<10}")

if __name__ == "__main__":
    test_classification_system()

