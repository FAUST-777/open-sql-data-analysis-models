# Google Sheets 統計空白欄位指南

## 📋 方法1: 直接在 Google Sheets 中使用函數（最簡單）

### 步驟：
1. 在 Google Sheets 中選擇一個空白儲存格
2. 輸入以下公式：

```
=COUNTBLANK(A:A)
```

### 說明：
- `A:A` 表示 A 欄的全部範圍
- 可以改為 `A2:A100` 等特定範圍
- 會自動統計該範圍內的空白儲存格數量

### 其他實用函數：

```excel
// 統計空白數量
=COUNTBLANK(A:A)

// 統計非空白數量
=COUNTA(A:A)

// 統計數字數量
=COUNT(A:A)

// 總行數
=ROWS(A:A)

// 空白比例
=COUNTBLANK(A:A)/ROWS(A:A)*100
```

## 📋 方法2: 使用 Python 自動化

### 安裝步驟：

```bash
# 安裝 gspread 和 Google API 客戶端
pip3 install gspread google-auth google-auth-oauthlib google-auth-httplib2
```

### 設定 Google API 認證：

1. **建立 Google Cloud 專案**
   - 前往 https://console.cloud.google.com/
   - 建立新專案

2. **啟用 Google Sheets API**
   - 在專案中啟用 "Google Sheets API"
   - 啟用 "Google Drive API"

3. **建立服務帳號**
   - 到「IAM 與管理」→「服務帳號」
   - 建立新服務帳號
   - 下載 JSON 金鑰檔案

4. **分享試算表給服務帳號**
   - 打開你的 Google Sheets
   - 點擊「共用」
   - 將服務帳號的 email（在 JSON 檔案中）加入為編輯者

### 使用範例：

```python
import gspread
from google.oauth2.service_account import Credentials

# 設定認證
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

CREDENTIALS_FILE = 'path/to/your/credentials.json'
creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
client = gspread.authorize(creds)

# 開啟試算表
spreadsheet = client.open_by_key('your_spreadsheet_id')
sheet = spreadsheet.worksheet('Sheet1')

# 取得 A 欄所有值
column_a = sheet.col_values(1)

# 統計空白
blank_count = sum(1 for cell in column_a if not cell or cell.strip() == '')
total_count = len(column_a)

print(f"空白數量: {blank_count}")
print(f"總數量: {total_count}")
print(f"空白比例: {blank_count/total_count*100:.2f}%")
```

## 📋 方法3: 使用 Google Apps Script（進階）

在 Google Sheets 中：
1. 點擊「擴充功能」→「Apps Script」
2. 輸入以下程式碼：

```javascript
function countBlanks() {
  var sheet = SpreadsheetApp.getActiveSheet();
  var range = sheet.getRange("A:A"); // 改為你要統計的欄位
  var values = range.getValues();
  
  var blankCount = 0;
  for (var i = 0; i < values.length; i++) {
    if (values[i][0] === '' || values[i][0] === null) {
      blankCount++;
    }
  }
  
  Logger.log("空白數量: " + blankCount);
  return blankCount;
}
```

## 🎯 快速參考

### 在 Google Sheets 中直接使用：

| 需求 | 公式 |
|------|------|
| 統計空白 | `=COUNTBLANK(A:A)` |
| 統計非空白 | `=COUNTA(A:A)` |
| 統計數字 | `=COUNT(A:A)` |
| 總行數 | `=ROWS(A:A)` |
| 空白比例 | `=COUNTBLANK(A:A)/ROWS(A:A)*100` |

### 特定範圍：

```
=COUNTBLANK(A2:A100)    // 統計 A2 到 A100 的空白
=COUNTBLANK(B:B)        // 統計 B 欄全部空白
```

## ⚠️ 注意事項

1. **COUNTBLANK 函數會計算**：
   - 完全空白的儲存格
   - 包含空字串的儲存格（如果公式返回 ""）

2. **不會計算**：
   - 包含空格的儲存格（會被視為有內容）
   - 包含 0 的儲存格

3. **如果要排除標題行**：
   ```
   =COUNTBLANK(A2:A)    // 從第2行開始統計
   ```


