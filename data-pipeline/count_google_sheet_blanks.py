# -*- coding: utf-8 -*-
"""
統計 Google Sheets 某個欄位的空白數量
"""
import gspread
from google.oauth2.service_account import Credentials

def count_blanks_in_column(spreadsheet_id, sheet_name, column_letter, start_row=1, end_row=None):
    """
    統計 Google Sheets 某欄位的空白數量
    
    Args:
        spreadsheet_id: Google Sheets 的 ID（從URL中取得）
        sheet_name: 工作表名稱
        column_letter: 欄位字母（例如 'A', 'B', 'C'）
        start_row: 開始行數（預設1）
        end_row: 結束行數（None表示到最後一行）
    
    Returns:
        空白數量
    """
    # 設定認證（需要先建立服務帳號）
    # 1. 到 Google Cloud Console 建立專案
    # 2. 啟用 Google Sheets API
    # 3. 建立服務帳號並下載 JSON 金鑰
    # 4. 將 JSON 金鑰檔案路徑填入下方
    
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    # 替換為你的 JSON 金鑰檔案路徑
    CREDENTIALS_FILE = '/path/to/your/credentials.json'
    
    try:
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
        client = gspread.authorize(creds)
        
        # 開啟試算表
        spreadsheet = client.open_by_key(spreadsheet_id)
        sheet = spreadsheet.worksheet(sheet_name)
        
        # 取得欄位範圍
        if end_row:
            range_str = f"{column_letter}{start_row}:{column_letter}{end_row}"
        else:
            # 取得最後一行
            all_values = sheet.get_all_values()
            end_row = len(all_values)
            range_str = f"{column_letter}{start_row}:{column_letter}{end_row}"
        
        # 取得欄位所有值
        values = sheet.get(range_str)
        
        # 統計空白
        blank_count = 0
        for row in values:
            if not row or (len(row) > 0 and (not row[0] or row[0].strip() == '')):
                blank_count += 1
        
        return blank_count, end_row
        
    except Exception as e:
        print(f"錯誤: {e}")
        return None, None

def count_blanks_simple(spreadsheet_url, sheet_name, column_letter):
    """
    簡化版本：使用試算表URL
    
    Args:
        spreadsheet_url: Google Sheets 的完整 URL
        sheet_name: 工作表名稱
        column_letter: 欄位字母
    """
    # 從 URL 中提取 ID
    # URL 格式: https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
    spreadsheet_id = spreadsheet_url.split('/d/')[1].split('/')[0]
    
    return count_blanks_in_column(spreadsheet_id, sheet_name, column_letter)

# 使用範例
if __name__ == "__main__":
    # 方法1: 使用試算表ID
    SPREADSHEET_ID = "your_spreadsheet_id_here"
    SHEET_NAME = "Sheet1"
    COLUMN = "A"  # 要統計的欄位
    
    blank_count, total_rows = count_blanks_in_column(
        SPREADSHEET_ID, 
        SHEET_NAME, 
        COLUMN,
        start_row=1,
        end_row=None  # None 表示統計到最後一行
    )
    
    if blank_count is not None:
        print(f"📊 統計結果:")
        print(f"   總行數: {total_rows}")
        print(f"   空白數量: {blank_count}")
        print(f"   非空白數量: {total_rows - blank_count}")
        print(f"   空白比例: {blank_count/total_rows*100:.2f}%")
    
    # 方法2: 使用試算表URL
    # SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/..."
    # blank_count, total_rows = count_blanks_simple(SPREADSHEET_URL, "Sheet1", "A")


