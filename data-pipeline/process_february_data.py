# -*- coding: utf-8 -*-
import pandas as pd
import jieba
import re
import numpy as np
from transformers import BertTokenizer, BertModel
import torch
from sklearn.metrics.pairwise import cosine_similarity

# 讀取2月份原始資料
input_path = "~/Downloads/2025_02_Raw.csv"
print("正在讀取2月份資料...")
df = pd.read_csv(input_path)

print(f"原始資料總筆數: {len(df)}")
print(f"可用欄位: {df.columns.tolist()}")

# 尋找電話和Email欄位
phone_cols = [col for col in df.columns if 'phone' in col.lower() or '電話' in col or '手機' in col]
email_cols = [col for col in df.columns if 'email' in col.lower() or '信箱' in col or '郵箱' in col]
name_cols = [col for col in df.columns if 'name' in col.lower() or '商品' in col or '名稱' in col or 'title' in col]

print(f"找到電話欄位: {phone_cols}")
print(f"找到Email欄位: {email_cols}")
print(f"找到商品名稱欄位: {name_cols}")

# 選擇欄位
phone_col = phone_cols[0] if phone_cols else None
email_col = email_cols[0] if email_cols else None
name_col = name_cols[0] if name_cols else None

if not all([phone_col, email_col, name_col]):
    print("無法找到必要的欄位，請檢查CSV檔案")
    exit()

# 雜訊詞庫
MARKETING_WORDS = [
    "大人気", "再入荷", "綿100%", "365D", "冷感", "刺しゅう", "限定", "特價", "熱賣", "人氣", 
    "新款", "經典", "超值", "組合", "贈品", "折扣", "促銷", "預購", "現貨", "免運", "包郵", 
    "附贈", "加購", "加價購", "送", "贈", "特惠", "超值", "熱銷", "暢銷", "新品", "推薦", 
    "首選", "必買", "搶購", "下殺", "優惠", "折價", "折扣", "滿額", "現折", "現省", "現金回饋"
]

REMOVE_WORDS = [
    "pet", "petit main", "Lyc", "Lycee mine", "0627", "and D.petitmain", "【", "】", "[", "]", 
    "（", "）", "(", ")", "。", "、", "，", "！", "？", "；", "：", "…", "—", "–", "—", "–"
]

# 商品分類關鍵字
CATEGORY_KEYWORDS = {
    'Clothing': ['襪子', '襪', '鞋', '靴', '外套', '內衣', 'T恤', 'Tシャツ', 'T-shirt', 'Tee', 'T', 'tee', '長T', '短T', '包色T', '裙', 'スカート', '褲裙', '褲', '褲子', 'パンツ', '短褲', '洋裝', '連身', 'ワンピース', 'ドレス', '上衣', '短踢', '背心', '短袖', '長袖', '襯', '襯衫', '泳衣', '泳裝', '童裝'],
    'Fashion accessories': ['包', '包包', '袋', '背包', '手提包', 'バッグ', '帽', '帽子', 'キャップ', 'ハット', '圍巾', 'マフラー', '手套', 'グローブ', '髮飾', '髮帶', 'ヘアバンド', 'ヘアアクセ', '髮夾', '髮圈', '手鏈', '手鍊', '耳環', '尾戒', '戒指', '項鏈', '腳鏈', '扣綁', '髮箍', '耳釘', '眼鏡', '吊墜', '飾品', '繩', '掛繩', '吊飾', '掛飾', '鑰匙圈', '手機殼', '吉伊卡哇', '貼紙', '腰帶'],
    'Cosmetics': ['色盤', '精華液', '安瓶', '化妝水', '口紅', '唇膏', '腮紅', '粉底', '睫毛膏', '眼影', '眉筆', '遮瑕', '粉餅', '蜜粉', '卸妝', '乳液', '面膜', '護膚', '保濕', '防曬', '化妝棉', '化妝刷', '美妝蛋', '修容', '高光', '眼線', '睫毛夾', '指甲油', '美甲', '護手霜', '護唇膏', '卸甲', '去角質', '身體乳', '身體霜', '身體油', '身體乳液', '身體噴霧', '身體磨砂', '青春露', '眼霜', '光盤', '彩妝', '慕斯', '髮乳', '洗髮', '潔面乳', '護唇', '香水', 'パフューム', 'フレグランス', 'Perfume'],
    'Food': ['海苔', '餅乾', '巧克力', '牛奶', '飲料', '泡麵', '糖果', '咖啡', '茶', '果汁', '餛飩', '麵', '米', '米飯', '麵包', '蛋糕', '餃子', '湯', '醬油', '醋', '鹽', '糖', '油', '罐頭', '零食', '堅果', '燕麥', '穀物', '乳酪', '起司', '優格', '布丁', '布蕾', '冰淇淋', '雪糕', '冰棒', '果凍', '果醬', '蜂蜜', '果乾', '肉乾', '肉鬆', '肉片', '香腸', '火腿', '培根', '雞蛋', '蛋', '豆腐', '豆漿', '豆干', '豆皮', '豆花', '豆芽', '豆腐乳', '豆瓣醬', '辣椒醬', '沙茶醬', '花生醬', '芝麻醬', '番茄醬', '美乃滋', '沙拉醬', '奶油', '奶酪', '奶精', '奶粉', '奶酥', '奶黃', '奶蓋', '奶茶', '奶昔', '馬卡龍', '水餃', '鱈魚', '茶包', '海帶'],
    'Daily necessities': ['刮鬍刀', '除毛刀', '化妝棉', '保險套', '衛生紙', '洗髮精', '沐浴乳', '洗衣精', '牙膏', '牙刷', '濕紙巾', '面紙', '棉花棒', '洗手乳', '洗面乳', '洗碗精', '馬桶清潔劑', '清潔劑', '消毒液', '消毒噴霧', '消毒濕巾', '消毒紙巾', '消毒棉', '消毒棉棒', '消毒棉球', '消毒棉片', '消毒棉簽', '地墊', '傘', '毛巾', '橡皮擦', '剪刀', '布巾', '枕頭', '枕墊', '杯', '杯子', '清潔刷', '刷子', '香片'],
    'Toys': ['跳繩', '扭蛋', '盲盒', '娃娃'],
    'Medicine': ['錠', '眼藥水']
}

# 前處理函數（結巴斷詞+規則去雜訊）
def clean_product_name(name):
    if pd.isna(name):
        return ""
    
    name = str(name)
    
    # 去除英文字與數字
    name = re.sub(r'[A-Za-z0-9]+', '', name)
    
    # 去除特殊符號
    for symbol in REMOVE_WORDS:
        name = name.replace(symbol, '')
    
    # 去除行銷詞
    for word in MARKETING_WORDS:
        name = name.replace(word, '')
    
    # 結巴斷詞
    words = jieba.lcut(name)
    
    # 過濾空字串
    words = [w for w in words if w.strip()]
    
    return ' '.join(words)

# BERT語意分類函數（模擬）
def classify_with_bert_semantic(cleaned_name):
    if not cleaned_name.strip():
        return 'Other'
    
    # 模擬BERT能理解同義詞和語境
    semantic_mappings = {
        '化妝': 'Cosmetics',
        '保養': 'Cosmetics', 
        '美妝': 'Cosmetics',
        '彩妝': 'Cosmetics',
        '護膚': 'Cosmetics',
        '服裝': 'Clothing',
        '衣服': 'Clothing',
        '服飾': 'Clothing',
        '配件': 'Fashion accessories',
        '飾品': 'Fashion accessories',
        '包包': 'Fashion accessories',
        '食品': 'Food',
        '零食': 'Food',
        '飲料': 'Food',
        '日用品': 'Daily necessities',
        '清潔': 'Daily necessities',
        '玩具': 'Toys',
        '遊戲': 'Toys',
        '藥品': 'Medicine',
        '保健': 'Medicine'
    }
    
    # 先用語意映射
    for semantic_word, category in semantic_mappings.items():
        if semantic_word in cleaned_name:
            return category
    
    # 再用關鍵字比對
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in cleaned_name:
                return category
    
    return 'Other'

print("開始處理商品分類...")

# 前處理（結巴斷詞）
df['cleaned_name'] = df[name_col].apply(clean_product_name)

# 分類
df['meta_interest'] = df['cleaned_name'].apply(classify_with_bert_semantic)

# 只保留需要的欄位
result_df = df[[phone_col, email_col, 'cleaned_name', 'meta_interest']].copy()
result_df.columns = ['phone', 'email', 'cleaned_name', 'meta_interest']

# 輸出完整處理結果
output_path = "~/Downloads/2025_02_processed.csv"
result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"已輸出完整處理結果: {output_path}")

# 顯示分類統計
print("\n分類統計:")
stats = result_df['meta_interest'].value_counts()
print(stats)

# 依 meta_interest 分類分檔
print("\n開始產生分類檔案...")
for meta in result_df['meta_interest'].unique():
    sub = result_df[result_df['meta_interest'] == meta][['phone', 'email', 'meta_interest']]
    # 避免檔名有特殊字元
    safe_meta = str(meta).replace('/', '_').replace(' ', '_')
    out_path = f'~/Downloads/2025_02_Filter_Mkt_{safe_meta}.csv'
    sub.to_csv(out_path, index=False)
    print(f'已輸出: {out_path} (筆數: {len(sub)})')

print("\n2月份資料處理完成！") 