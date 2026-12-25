# 商品分類權重規則表

## 基本原則

### 1. 功能優先原則
- **功能性商品 > 裝飾性商品**
- 例如：實用包包 > 裝飾性貼紙

### 2. 主要用途優先原則
- **主要用途 > 次要用途**
- 例如：T恤（主要用途：穿著）> 食物（次要用途：圖案）

### 3. 實體商品優先原則
- **實體商品 > 虛擬商品**
- 例如：實體玩具 > 數位貼圖

## 詳細權重規則表

| 商品類型組合 | 權重排序 | 說明 | 範例 |
|-------------|---------|------|------|
| **服裝 + 食物** | 服裝 > 食物 | 服裝是主要功能，食物是圖案/主題 | 兔子TEE > 兔子餅乾 |
| **服裝 + 玩具** | 服裝 > 玩具 | 服裝是主要功能，玩具是圖案/主題 | 卡通T恤 > 卡通娃娃 |
| **服裝 + 化妝品** | 服裝 > 化妝品 | 服裝是主要功能，化妝品是圖案/主題 | 美妝T恤 > 美妝用品 |
| **包包 + 食物** | 包包 > 食物 | 包包是主要功能，食物是圖案/主題 | 食物圖案包包 > 食物本身 |
| **鞋子 + 玩具** | 鞋子 > 玩具 | 鞋子是主要功能，玩具是圖案/主題 | 卡通鞋 > 卡通玩具 |
| **帽子 + 食物** | 帽子 > 食物 | 帽子是主要功能，食物是圖案/主題 | 食物圖案帽 > 食物本身 |

## 特殊情況處理

### 1. 複合商品
- **主要材質/功能決定分類**
- 例如：棉質T恤 → Clothing（不是Cotton）

### 2. 品牌商品
- **品牌主題 > 商品類型**
- 例如：Hello Kitty T恤 → Entertainment（不是Clothing）

### 3. 季節性商品
- **季節性功能 > 一般功能**
- 例如：泳裝 → Clothing（不是Swimwear）

## 權重分數系統

| 分類 | 權重分數 | 說明 |
|------|---------|------|
| **Clothing** | 100 | 服裝類別最高權重 |
| **Fashion accessories** | 90 | 時尚配件次高權重 |
| **Entertainment** | 80 | 娛樂品牌商品 |
| **Toys** | 70 | 玩具類別 |
| **Cosmetics** | 60 | 化妝品類別 |
| **Food** | 50 | 食物類別 |
| **Daily necessities** | 40 | 日用品類別 |
| **Medicine** | 30 | 藥品類別 |
| **Other** | 10 | 其他類別最低權重 |

## 實際應用規則

### 1. 多關鍵字匹配
```python
# 當商品名稱包含多個關鍵字時
def calculate_category_weight(product_name):
    weights = {}
    
    # 檢查每個關鍵字並累加權重
    for keywords, category in KEYWORD_TO_META:
        for kw in keywords:
            if kw in product_name:
                weights[category] = weights.get(category, 0) + CATEGORY_WEIGHTS[category]
    
    # 返回權重最高的分類
    return max(weights, key=weights.get) if weights else "Other"
```

### 2. 優先級處理
```python
# 處理特殊情況的優先級
PRIORITY_RULES = {
    'brand_override': {
        'Hello Kitty': 'Entertainment',
        'Disney': 'Entertainment',
        'Sanrio': 'Entertainment'
    },
    'function_override': {
        'T恤': 'Clothing',
        'T-shirt': 'Clothing',
        'Tee': 'Clothing'
    }
}
```

## 建議的改進方向

### 1. 增加權重系統
- 為每個關鍵字設定權重分數
- 根據權重總和決定最終分類

### 2. 增加上下文分析
- 分析商品名稱的語法結構
- 識別主要功能和次要功能

### 3. 增加品牌識別
- 優先識別品牌名稱
- 品牌商品優先歸類到品牌相關分類

### 4. 增加材質識別
- 識別商品材質
- 材質不影響主要分類，但可作為輔助信息

## 範例應用

| 商品名稱 | 識別關鍵字 | 權重計算 | 最終分類 |
|---------|-----------|---------|---------|
| 兔子TEE | TEE(100) + 兔子(0) | Clothing: 100 | Clothing |
| Hello Kitty T恤 | Hello Kitty(80) + T恤(100) | Entertainment: 80, Clothing: 100 | Clothing |
| 迪士尼包包 | 迪士尼(80) + 包包(90) | Entertainment: 80, Fashion accessories: 90 | Fashion accessories |
| 卡通帽子 | 帽子(90) + 卡通(0) | Fashion accessories: 90 | Fashion accessories |

