# -*- coding: utf-8 -*-
import pandas as pd
import jieba
import re
import numpy as np

# 讀取4月份原始資料
input_path = "~/Downloads/2025_04_raw.csv"
df = pd.read_csv(input_path)

print(f"原始資料總筆數: {len(df)}")

# 使用相同的隨機種子抽樣25萬筆（與之前相同）
sample_size = 250000
np.random.seed(42)
df_sample = df.sample(n=sample_size, random_state=42)

print(f"抽樣筆數: {len(df_sample)}")

# 雜訊詞庫（與之前相同）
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

# 商品分類關鍵字（與之前相同）
CATEGORY_KEYWORDS = {
    'Clothing': ['襪子', '襪', '鞋', '靴', '外套', '內衣', 'T恤', 'Tシャツ', 'T-shirt', 'Tee', 'T', 'tee', '長T', '短T', '包色T', '裙', 'スカート', '褲裙', '褲', '褲子', 'パンツ', '短褲', '洋裝', '連身', 'ワンピース', 'ドレス', '上衣', '短踢', '背心', '短袖', '長袖', '襯', '襯衫', '泳衣', '泳裝', '童裝'],
    'Fashion accessories': ['包', '包包', '袋', '背包', '手提包', 'バッグ', '帽', '帽子', 'キャップ', 'ハット', '圍巾', 'マフラー', '手套', 'グローブ', '髮飾', '髮帶', 'ヘアバンド', 'ヘアアクセ', '髮夾', '髮圈', '手鏈', '手鍊', '耳環', '尾戒', '戒指', '項鏈', '腳鏈', '扣綁', '髮箍', '耳釘', '眼鏡', '吊墜', '飾品', '繩', '掛繩', '吊飾', '掛飾', '鑰匙圈', '手機殼', '吉伊卡哇', '貼紙', '腰帶'],
    'Cosmetics': ['色盤', '精華液', '安瓶', '化妝水', '口紅', '唇膏', '腮紅', '粉底', '睫毛膏', '眼影', '眉筆', '遮瑕', '粉餅', '蜜粉', '卸妝', '乳液', '面膜', '護膚', '保濕', '防曬', '化妝棉', '化妝刷', '美妝蛋', '修容', '高光', '眼線', '睫毛夾', '指甲油', '美甲', '護手霜', '護唇膏', '卸甲', '去角質', '身體乳', '身體霜', '身體油', '身體乳液', '身體噴霧', '身體磨砂', '青春露', '眼霜', '光盤', '彩妝', '慕斯', '髮乳', '洗髮', '潔面乳', '護唇', '香水', 'パフューム', 'フレグランス', 'Perfume'],
    'Food': ['海苔', '餅乾', '巧克力', '牛奶', '飲料', '泡麵', '糖果', '咖啡', '茶', '果汁', '餛飩', '麵', '米', '米飯', '麵包', '蛋糕', '餃子', '湯', '醬油', '醋', '鹽', '糖', '油', '罐頭', '零食', '堅果', '燕麥', '穀物', '乳酪', '起司', '優格', '布丁', '布蕾', '冰淇淋', '雪糕', '冰棒', '果凍', '果醬', '蜂蜜', '果乾', '肉乾', '肉鬆', '肉片', '香腸', '火腿', '培根', '雞蛋', '蛋', '豆腐', '豆漿', '豆干', '豆皮', '豆花', '豆芽', '豆腐乳', '豆瓣醬', '辣椒醬', '沙茶醬', '花生醬', '芝麻醬', '番茄醬', '美乃滋', '沙拉醬', '奶油', '奶酪', '奶精', '奶粉', '奶酥', '奶黃', '奶蓋', '奶茶', '奶昔', '馬卡龍', '水餃', '鱈魚', '茶包', '海帶'],
    'Daily necessities': ['刮鬍刀', '除毛刀', '化妝棉', '保險套', '衛生紙', '洗髮精', '沐浴乳', '洗衣精', '牙膏', '牙刷', '濕紙巾', '面紙', '棉花棒', '洗手乳', '洗面乳', '洗碗精', '馬桶清潔劑', '清潔劑', '消毒液', '消毒噴霧', '消毒濕巾', '消毒紙巾', '消毒棉', '消毒棉棒', '消毒棉球', '消毒棉片', '消毒棉簽', '地墊', '傘', '毛巾', '橡皮擦', '剪刀', '布巾', '枕頭', '枕墊', '杯', '杯子', '清潔刷', '刷子', '香片'],
    'Toys': ['跳繩', '扭蛋', '盲盒', '娃娃'],
    'Medicine': ['錠', '眼藥水']
}

# 前處理函數（只用結巴斷詞+規則去雜訊）
def clean_product_name_jieba_only(name):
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

# 分類函數（只用關鍵字比對）
def classify_jieba_only(cleaned_name):
    if not cleaned_name.strip():
        return 'Other'
    
    # 用關鍵字比對分類
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in cleaned_name:
                return category
    
    return 'Other'

# 假設商品名稱欄位為 'name'，請根據實際欄位名稱調整
name_column = 'name'

if name_column in df_sample.columns:
    # 只用結巴斷詞處理
    df_sample['cleaned_name_jieba_only'] = df_sample[name_column].apply(clean_product_name_jieba_only)
    df_sample['meta_interest_jieba_only'] = df_sample['cleaned_name_jieba_only'].apply(classify_jieba_only)
    
    # 選擇需要的欄位
    result_df = df_sample[[name_column, 'cleaned_name_jieba_only', 'meta_interest_jieba_only']].copy()
    
    # 重新命名欄位
    result_df.columns = ['原始商品名稱', '結巴精煉後商品名稱', '結巴分類結果']
    
    # 輸出結果
    output_path = "~/Downloads/2025_04_check_jieba_only.csv"
    result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"已輸出結巴斷詞驗證檔案: {output_path}")
    
    # 顯示分類統計
    print("\n結巴斷詞分類統計:")
    stats = result_df['結巴分類結果'].value_counts()
    print(stats)
    
else:
    print(f"找不到欄位 '{name_column}'，請檢查CSV檔案欄位名稱")
    print("可用欄位:", df_sample.columns.tolist()) 