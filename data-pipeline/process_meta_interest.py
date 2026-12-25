# -*- coding: utf-8 -*-
import pandas as pd
import jieba
import numpy as np
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import platform
import os
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# 設定中文字體
def set_chinese_font():
    system = platform.system()
    if system == "Darwin":  # macOS
        chinese_fonts = ['PingFang HK', 'PingFang SC', 'STHeiti', 'Hiragino Sans GB', 'Arial Unicode MS']
    elif system == "Windows":
        chinese_fonts = ['Microsoft YaHei', 'SimHei', 'SimSun', 'Arial Unicode MS']
    else:  # Linux
        chinese_fonts = ['WenQuanYi Micro Hei', 'DejaVu Sans', 'Arial Unicode MS']
    
    available_font = None
    for font in chinese_fonts:
        try:
            fm.findfont(font)
            available_font = font
            break
        except:
            continue
    
    if available_font:
        plt.rcParams['font.family'] = available_font
        print(f"使用字體: {available_font}")
    else:
        plt.rcParams['font.family'] = 'DejaVu Sans'
        print("使用預設字體 (可能無法顯示中文)")

# 設定字體
set_chinese_font()

# 商品分類標籤
CATEGORY_LABELS = [
    "服裝", "鞋靴", "包包", "配飾", "美妝", "數位", "家電", "運動", "母嬰", "食品",
    "家居", "書籍", "汽車", "珠寶", "寵物", "戶外", "遊戲", "音樂", "電影", "其他"
]

def load_and_setup_model():
    """載入並設定BERT模型"""
    print("正在載入BERT模型...")
    
    # 使用中文BERT模型
    model_name = "hfl/chinese-bert-wwm-ext"
    
    try:
        # 載入tokenizer和模型
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSequenceClassification.from_pretrained(
            model_name, 
            num_labels=len(CATEGORY_LABELS)
        )
        
        # 創建分類pipeline
        classifier = pipeline(
            "text-classification",
            model=model,
            tokenizer=tokenizer,
            device=0 if torch.cuda.is_available() else -1
        )
        
        print("BERT模型載入成功！")
        return classifier
        
    except Exception as e:
        print(f"載入模型失敗: {e}")
        print("使用預設分類方法...")
        return None

def classify_product_name(product_name, classifier=None):
    """分類商品名稱"""
    if classifier is None:
        # 預設分類邏輯（基於關鍵字）
        return classify_by_keywords(product_name)
    
    try:
        # 使用BERT模型分類
        result = classifier(product_name[:512])  # 限制長度
        predicted_label = result[0]['label']
        confidence = result[0]['score']
        
        # 將數字標籤轉換為實際類別名稱
        if predicted_label.isdigit():
            label_idx = int(predicted_label)
            if 0 <= label_idx < len(CATEGORY_LABELS):
                return CATEGORY_LABELS[label_idx], confidence
        
        return "其他", confidence
        
    except Exception as e:
        print(f"BERT分類失敗: {e}")
        return classify_by_keywords(product_name)

def classify_by_keywords(product_name):
    """基於關鍵字的預設分類方法"""
    name_lower = product_name.lower()
    
    # 服裝類
    if any(word in name_lower for word in ['褲', '衣', '裙', '外套', '毛衣', 't恤', '襯衫', '洋裝', '套裝']):
        return "服裝", 0.8
    
    # 鞋靴類
    elif any(word in name_lower for word in ['鞋', '靴', '運動鞋', '高跟鞋', '涼鞋', '拖鞋']):
        return "鞋靴", 0.8
    
    # 包包類
    elif any(word in name_lower for word in ['包', '袋', '背包', '手提包', '錢包', '行李箱']):
        return "包包", 0.8
    
    # 配飾類
    elif any(word in name_lower for word in ['項鍊', '手錶', '戒指', '耳環', '帽子', '圍巾', '皮帶']):
        return "配飾", 0.8
    
    # 美妝類
    elif any(word in name_lower for word in ['化妝品', '護膚', '香水', '口紅', '粉底', '面膜']):
        return "美妝", 0.8
    
    # 數位類
    elif any(word in name_lower for word in ['手機', '電腦', '平板', '相機', '耳機', '充電器']):
        return "數位", 0.8
    
    # 家電類
    elif any(word in name_lower for word in ['電視', '冰箱', '洗衣機', '空調', '電飯煲', '微波爐']):
        return "家電", 0.8
    
    # 運動類
    elif any(word in name_lower for word in ['運動', '健身', '瑜伽', '跑步', '籃球', '足球']):
        return "運動", 0.8
    
    # 母嬰類
    elif any(word in name_lower for word in ['嬰兒', '兒童', '玩具', '奶粉', '尿布', '奶瓶']):
        return "母嬰", 0.8
    
    # 食品類
    elif any(word in name_lower for word in ['零食', '飲料', '糖果', '餅乾', '巧克力', '茶']):
        return "食品", 0.8
    
    # 家居類
    elif any(word in name_lower for word in ['家具', '裝飾', '燈具', '床單', '窗簾', '地毯']):
        return "家居", 0.8
    
    # 書籍類
    elif any(word in name_lower for word in ['書', '雜誌', '小說', '教科書', '漫畫']):
        return "書籍", 0.8
    
    # 汽車類
    elif any(word in name_lower for word in ['汽車', '輪胎', '機油', '導航', '行車記錄器']):
        return "汽車", 0.8
    
    # 珠寶類
    elif any(word in name_lower for word in ['鑽石', '黃金', '銀飾', '珍珠', '寶石']):
        return "珠寶", 0.8
    
    # 寵物類
    elif any(word in name_lower for word in ['寵物', '狗', '貓', '飼料', '玩具', '用品']):
        return "寵物", 0.8
    
    # 戶外類
    elif any(word in name_lower for word in ['露營', '登山', '釣魚', '帳篷', '睡袋']):
        return "戶外", 0.8
    
    # 遊戲類
    elif any(word in name_lower for word in ['遊戲', '電玩', 'ps5', 'switch', 'xbox']):
        return "遊戲", 0.8
    
    # 音樂類
    elif any(word in name_lower for word in ['音樂', 'cd', '唱片', '樂器', '吉他', '鋼琴']):
        return "音樂", 0.8
    
    # 電影類
    elif any(word in name_lower for word in ['電影', 'dvd', '藍光', '海報', '周邊']):
        return "電影", 0.8
    
    else:
        return "其他", 0.5

def process_data_with_classification():
    """處理資料並進行分類"""
    print("開始處理資料...")
    
    # 讀取CSV檔案
    input_path = "~/Downloads/2025_06_Meta_item.csv"
    df = pd.read_csv(input_path)
    
    print(f"原始資料: {len(df)} 筆")
    
    # 載入模型
    classifier = load_and_setup_model()
    
    # 處理商品名稱並分類
    print("正在進行商品分類...")
    
    # 使用jieba進行斷字
    df['segmented_name'] = df['name'].fillna('').apply(lambda x: ' '.join(jieba.cut(str(x))))
    
    # 分類結果
    classification_results = []
    confidence_scores = []
    
    for idx, row in tqdm(df.iterrows(), total=len(df), desc="分類進度"):
        product_name = str(row['name'])
        category, confidence = classify_product_name(product_name, classifier)
        classification_results.append(category)
        confidence_scores.append(confidence)
        
        # 每1000筆顯示進度
        if (idx + 1) % 1000 == 0:
            print(f"已處理 {idx + 1} 筆資料...")
    
    # 添加分類結果到DataFrame
    df['meta_interest'] = classification_results
    df['confidence'] = confidence_scores
    
    print("分類完成！")
    
    # 統計分類結果
    category_stats = df['meta_interest'].value_counts()
    print("\n分類統計:")
    for category, count in category_stats.items():
        print(f"{category}: {count} 筆")
    
    # 儲存結果
    output_path = "~/Downloads/2025_06_Meta_item_with_meta_interest.csv"
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"\n已儲存分類結果: {output_path}")
    
    return df, category_stats

def create_visualization(category_stats):
    """創建視覺化圖表"""
    print("正在創建視覺化圖表...")
    
    # 設定圖表樣式
    plt.style.use('default')
    plt.rcParams['figure.figsize'] = (16, 10)
    
    # 創建子圖
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
    
    # 第一個子圖：分類數量分布
    colors = plt.cm.Set3(np.linspace(0, 1, len(category_stats)))
    bars1 = ax1.bar(range(len(category_stats)), category_stats.values, color=colors, alpha=0.8)
    ax1.set_xlabel('商品類別', fontsize=14, fontweight='bold')
    ax1.set_ylabel('商品數量', fontsize=14, fontweight='bold')
    ax1.set_title('各Meta興趣商品類別分布', fontsize=16, fontweight='bold')
    ax1.set_xticks(range(len(category_stats)))
    ax1.set_xticklabels(category_stats.index, rotation=45, ha='right', fontsize=10)
    ax1.grid(True, alpha=0.3, axis='y')
    
    # 在柱狀圖上添加數值標籤
    for i, (bar, count) in enumerate(zip(bars1, category_stats.values)):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(category_stats.values) * 0.01,
                f'{count:,}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 第二個子圖：圓餅圖
    wedges, texts, autotexts = ax2.pie(category_stats.values, labels=category_stats.index, 
                                       autopct='%1.1f%%', startangle=90, colors=colors)
    ax2.set_title('商品類別占比分布', fontsize=16, fontweight='bold')
    
    # 美化圓餅圖文字
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)
    
    plt.tight_layout()
    
    # 儲存圖表
    output_img = "~/Downloads/2025_06_Meta_item_meta_interest_chart.png"
    plt.savefig(output_img, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"已輸出圖表: {output_img}")
    
    # 顯示圖表
    plt.show()
    
    return fig

def main():
    """主函數"""
    print("=== Meta Interest 商品分類分析 ===")
    print("使用 jieba 斷字 + BERT 模型分類")
    print()
    
    try:
        # 處理資料並分類
        df, category_stats = process_data_with_classification()
        
        # 創建視覺化圖表
        fig = create_visualization(category_stats)
        
        # 輸出詳細統計
        stats_output = "~/Downloads/2025_06_Meta_item_meta_interest_stats.csv"
        stats_df = pd.DataFrame({
            '商品類別': category_stats.index,
            '商品數量': category_stats.values,
            '占比(%)': (category_stats.values / len(df) * 100).round(2)
        })
        stats_df.to_csv(stats_output, index=False, encoding='utf-8-sig')
        print(f"已輸出統計資料: {stats_output}")
        
        print("\n=== 處理完成 ===")
        print(f"總商品數: {len(df):,}")
        print(f"分類類別數: {len(category_stats)}")
        print(f"主要輸出檔案:")
        print(f"1. 分類結果CSV: ~/Downloads/2025_06_Meta_item_with_meta_interest.csv")
        print(f"2. 統計圖表: ~/Downloads/2025_06_Meta_item_meta_interest_chart.png")
        print(f"3. 統計資料: {stats_output}")
        
    except Exception as e:
        print(f"處理過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 