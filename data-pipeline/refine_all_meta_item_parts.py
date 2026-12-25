# -*- coding: utf-8 -*-
import pandas as pd
import jieba
import re
import os
from meta_interest_categories import META_INTEREST_CATEGORIES

# 擴充商品關鍵字與Meta分類對應（含用戶新補充）
KEYWORD_META_MAP = [
    # 服飾/配件
    (['襪子', '襪', 'ソックス', 'Socks'], 'Clothing'),
    (['鞋', '靴', 'サンダル', 'シューズ', 'ブーツ'], 'Fashion accessories'),
    (['外套', 'ジャケット', 'コート'], 'Clothing'),
    (['內衣', 'ブラジャー', '內褲', 'パンツ'], 'Clothing'),
    (['包', '包包', '袋', '背包', '手提包', 'バッグ'], 'Fashion accessories'),
    (['帽', '帽子', 'キャップ', 'ハット'], 'Fashion accessories'),
    (['T恤', 'Tシャツ', 'T-shirt', 'Tee', 'T', 'tee', '長T', '短T', '包色T'], 'Clothing'),
    (['裙', 'スカート', '褲裙'], 'Clothing'),
    (['褲', '褲子', 'パンツ', '短褲'], 'Clothing'),
    (['洋裝', '連身', 'ワンピース', 'ドレス'], 'Clothing'),
    (['圍巾', 'マフラー'], 'Fashion accessories'),
    (['手套', 'グローブ'], 'Fashion accessories'),
    (['髮飾', '髮帶', 'ヘアバンド', 'ヘアアクセ', '髮夾', '髮圈', '手鏈', '手鍊', '耳環', '尾戒', '戒指', '項鏈', '腳鏈', '扣綁', '髮箍', '耳釘', '眼鏡', '吊墜'], 'Fashion accessories'),
    (['飾品', '繩', '掛繩', '吊飾', '掛飾', '鑰匙圈', '手機殼', '吉伊卡哇', '貼紙'], 'Fashion accessories'),
    (['娃娃'], 'Toys'),
    (['腰帶'], 'Fashion accessories'),
    # 童裝
    (['童裝'], 'Clothing'),
    # 居家用品
    (['地墊', '傘', '毛巾', '橡皮擦', '剪刀', '布巾', '枕頭', '枕墊', '杯', '杯子', '清潔刷', '刷子', '香片'], 'Daily necessities'),
    # 化妝品/美妝/保養
    (['色盤', '精華液', '安瓶', '化妝水', '口紅', '唇膏', '腮紅', '粉底', '睫毛膏', '眼影', '眉筆', '遮瑕', '粉餅', '蜜粉', '卸妝', '乳液', '面膜', '護膚', '保濕', '防曬', '化妝棉', '化妝刷', '美妝蛋', '修容', '高光', '眼線', '睫毛夾', '指甲油', '美甲', '護手霜', '護唇膏', '卸甲', '去角質', '身體乳', '身體霜', '身體油', '身體乳液', '身體噴霧', '身體磨砂', '青春露', '眼霜', '光盤', '彩妝', '慕斯', '髮乳', '洗髮', '潔面乳', '護唇'], 'Cosmetics'),
    # 香水
    (['香水', 'パフューム', 'フレグランス', 'Perfume'], 'Cosmetics'),
    # 食品
    (['海苔', '餅乾', '巧克力', '牛奶', '飲料', '泡麵', '糖果', '咖啡', '茶', '果汁', '餛飩', '麵', '米', '米飯', '麵包', '蛋糕', '餃子', '湯', '醬油', '醋', '鹽', '糖', '油', '罐頭', '零食', '堅果', '燕麥', '穀物', '乳酪', '起司', '優格', '布丁', '布蕾', '冰淇淋', '雪糕', '冰棒', '果凍', '果醬', '蜂蜜', '果乾', '肉乾', '肉鬆', '肉片', '香腸', '火腿', '培根', '雞蛋', '豆腐', '豆漿', '豆干', '豆皮', '豆花', '豆芽', '豆腐乳', '豆瓣醬', '辣椒醬', '沙茶醬', '花生醬', '芝麻醬', '番茄醬', '美乃滋', '沙拉醬', '奶油', '奶酪', '奶精', '奶粉', '奶酥', '奶黃', '奶蓋', '奶茶', '奶昔', '馬卡龍', '水餃', '鱈魚', '茶包', '海帶'], 'Food'),
    # 維他命/藥品
    (['錠', '眼藥水'], 'Medicine'),
    # 日用品
    (['刮鬍刀', '除毛刀', '化妝棉', '保險套', '衛生紙', '洗髮精', '沐浴乳', '洗衣精', '牙膏', '牙刷', '濕紙巾', '面紙', '棉花棒', '洗手乳', '洗面乳', '洗碗精', '馬桶清潔劑', '清潔劑', '消毒液', '消毒噴霧', '消毒濕巾', '消毒紙巾', '消毒棉', '消毒棉棒', '消毒棉球', '消毒棉片', '消毒棉簽'], 'Daily necessities'),
    # 玩具
    (['跳繩', '盲盒', '扭蛋'], 'Toys'),
    # 衣服
    (['上衣', '短踢', '背心', '短袖', '長袖', '襯', '襯衫', '泳衣', '泳裝'], 'Clothing'),
    # 褲子
    (['褲子', '短褲'], 'Clothing'),
]

# 取得所有關鍵字
ALL_KEYWORDS = []
for kw_list, _ in KEYWORD_META_MAP:
    ALL_KEYWORDS.extend(kw_list)
ALL_KEYWORDS = list(set(ALL_KEYWORDS))

# 英文、數字正則
EN_NUM_RE = re.compile(r'[A-Za-z0-9]+')

# 處理單一檔案
def process_file(path):
    df = pd.read_csv(path)
    items = []
    meta_interests = []
    for name in df['name'].astype(str):
        # 去除英文字與數字
        name_clean = EN_NUM_RE.sub('', name)
        # 斷詞
        words = list(jieba.cut(name_clean))
        # 關鍵字命中
        found = None
        found_meta = 'Other'
        # 先判斷玩具類的扭蛋
        if '扭蛋' in name_clean:
            found = '扭蛋'
            found_meta = 'Toys'
        else:
            for kw_list, meta in KEYWORD_META_MAP:
                for kw in kw_list:
                    if kw == '蛋':
                        # '蛋' 權重下降，僅當無其他詞時才命中
                        # 若 name_clean 僅有'蛋'或'蛋'不是其他詞一部分才算
                        if found is None and re.fullmatch(r'.*蛋.*', name_clean) and not any(k in name_clean for k in ALL_KEYWORDS if k != '蛋'):
                            found = '蛋'
                            found_meta = meta
                    elif kw in name_clean:
                        found = kw
                        found_meta = meta
                        break
                if found:
                    break
        # 若沒命中，item為空
        items.append(found if found else '')
        meta_interests.append(found_meta)
    df['item'] = items
    df['meta_interest'] = meta_interests
    df.to_csv(path, index=False)
    print(f'已覆蓋: {path}')

# 處理所有分檔
for i in range(1, 10):
    part_path = f'~/Downloads/2025_06_meta_item_part{i}.csv'
    if os.path.exists(part_path):
        process_file(part_path) 