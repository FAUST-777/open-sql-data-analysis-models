# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm
import platform

# 設定中文字體
def set_chinese_font():
    system = platform.system()
    if system == "Darwin":  # macOS
        # 嘗試使用系統中文字體
        chinese_fonts = ['PingFang HK', 'PingFang SC', 'STHeiti', 'Hiragino Sans GB', 'Arial Unicode MS']
    elif system == "Windows":
        chinese_fonts = ['Microsoft YaHei', 'SimHei', 'SimSun', 'Arial Unicode MS']
    else:  # Linux
        chinese_fonts = ['WenQuanYi Micro Hei', 'DejaVu Sans', 'Arial Unicode MS']
    
    # 尋找可用的中文字體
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
        # 如果找不到中文字體，使用支援Unicode的字體
        plt.rcParams['font.family'] = 'DejaVu Sans'
        print("使用預設字體 (可能無法顯示中文)")

# 設定字體
set_chinese_font()

# 讀取新CSV
input_path = "~/Downloads/2025_06_Meta_item.csv"
df = pd.read_csv(input_path)

print("CSV檔案資訊:")
print(f"總行數: {len(df)}")
print(f"欄位名稱: {df.columns.tolist()}")
print("\n前5行資料:")
print(df.head())

# 分析現有欄位的資料
print("\n=== 資料分析 ===")

# 分析email欄位
if 'email' in df.columns:
    print(f"\nEmail欄位統計:")
    print(f"唯一email數量: {df['email'].nunique()}")
    print(f"空值數量: {df['email'].isnull().sum()}")

# 分析phone欄位
if 'phone' in df.columns:
    print(f"\nPhone欄位統計:")
    print(f"唯一phone數量: {df['phone'].nunique()}")
    print(f"空值數量: {df['phone'].isnull().sum()}")

# 分析name欄位
if 'name' in df.columns:
    print(f"\nName欄位統計:")
    print(f"唯一name數量: {df['name'].nunique()}")
    print(f"空值數量: {df['name'].isnull().sum()}")
    
    # 分析商品名稱長度分布
    name_lengths = df['name'].str.len()
    print(f"商品名稱平均長度: {name_lengths.mean():.1f}")
    print(f"商品名稱最短: {name_lengths.min()}")
    print(f"商品名稱最長: {name_lengths.max()}")

# 畫圖 - 商品名稱長度分布
plt.figure(figsize=(15, 8))

# 第一個子圖：商品名稱長度分布
plt.subplot(1, 2, 1)
plt.hist(name_lengths, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
plt.xlabel('商品名稱長度 (字元數)', fontsize=12)
plt.ylabel('頻率', fontsize=12)
plt.title('商品名稱長度分布', fontsize=14, fontweight='bold')
plt.grid(True, alpha=0.3)

# 第二個子圖：前10個最常見的商品名稱
plt.subplot(1, 2, 2)
top_names = df['name'].value_counts().head(10)

# 處理長商品名稱，截斷並添加省略號
y_labels = []
for name in top_names.index:
    if len(name) > 25:
        y_labels.append(name[:22] + '...')
    else:
        y_labels.append(name)

# 創建水平條形圖
bars = plt.barh(range(len(top_names)), top_names.values, color='lightcoral', alpha=0.8)
plt.yticks(range(len(top_names)), y_labels, fontsize=10)
plt.xlabel('出現次數', fontsize=12)
plt.title('前10個最常見的商品名稱', fontsize=14, fontweight='bold')
plt.grid(True, alpha=0.3, axis='x')

# 在條形圖上添加數值標籤
for i, (bar, count) in enumerate(zip(bars, top_names.values)):
    plt.text(count + max(top_names.values) * 0.01, i, str(count), 
             va='center', ha='left', fontsize=10, fontweight='bold')

plt.tight_layout()

# 存圖
output_img = "~/Downloads/2025_06_Meta_item_analysis_fixed.png"
plt.savefig(output_img, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\n已輸出修正版分析圖: {output_img}")

# 輸出詳細統計到CSV
stats_output = "~/Downloads/2025_06_Meta_item_stats.csv"
stats_data = {
    '統計項目': ['總行數', '唯一email數量', '唯一phone數量', '唯一商品名稱數量', '商品名稱平均長度'],
    '數值': [len(df), df['email'].nunique(), df['phone'].nunique(), df['name'].nunique(), round(name_lengths.mean(), 1)]
}
stats_df = pd.DataFrame(stats_data)
stats_df.to_csv(stats_output, index=False, encoding='utf-8-sig')
print(f"已輸出統計資料: {stats_output}")

# 顯示圖表
plt.show() 