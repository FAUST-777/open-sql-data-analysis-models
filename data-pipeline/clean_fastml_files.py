# -*- coding: utf-8 -*-
import os
import pandas as pd
import glob

def clean_fastml_files():
    """清理FastML檔案，保留指定欄位並重新命名"""
    
    # 設定路徑
    downloads_path = "~/Downloads"
    
    # 處理1月和7月的FastML檔案
    months = ["01", "07"]
    
    for month in months:
        print(f"\n=== 處理 {month} 月檔案 ===")
        
        # 尋找所有FastML檔案
        pattern = f"{downloads_path}/2025_{month}_FastML_*.csv"
        fastml_files = glob.glob(pattern)
        
        if not fastml_files:
            print(f"找不到 {month} 月的FastML檔案")
            continue
            
        print(f"找到 {len(fastml_files)} 個檔案")
        
        for file_path in fastml_files:
            try:
                # 讀取CSV
                df = pd.read_csv(file_path)
                print(f"處理: {os.path.basename(file_path)}")
                print(f"  原始欄位: {list(df.columns)}")
                print(f"  原始筆數: {len(df)}")
                
                # 檢查必要欄位是否存在
                required_cols = ['email', 'phone', 'ml_label']
                missing_cols = [col for col in required_cols if col not in df.columns]
                
                if missing_cols:
                    print(f"  警告: 缺少欄位 {missing_cols}")
                    continue
                
                # 保留指定欄位並重新命名
                cleaned_df = df[['email', 'phone', 'ml_label']].copy()
                cleaned_df = cleaned_df.rename(columns={'ml_label': 'meta_interest'})
                
                print(f"  清理後欄位: {list(cleaned_df.columns)}")
                print(f"  清理後筆數: {len(cleaned_df)}")
                
                # 生成新的檔案名稱
                base_name = os.path.basename(file_path)
                new_name = base_name.replace("FastML_", "okML_")
                new_path = os.path.join(downloads_path, new_name)
                
                # 儲存清理後的檔案
                cleaned_df.to_csv(new_path, index=False, encoding='utf-8-sig')
                print(f"  已輸出: {new_name}")
                
                # 顯示類別分布
                category_counts = cleaned_df['meta_interest'].value_counts()
                print(f"  類別分布:")
                for category, count in category_counts.items():
                    print(f"    {category}: {count}")
                
            except Exception as e:
                print(f"  錯誤處理檔案 {file_path}: {e}")
                continue
    
    print("\n=== 清理完成 ===")
    
    # 顯示所有生成的okML檔案
    print("\n生成的okML檔案:")
    for month in months:
        pattern = f"{downloads_path}/2025_{month}_okML_*.csv"
        okml_files = glob.glob(pattern)
        if okml_files:
            print(f"\n{month}月:")
            for file_path in okml_files:
                file_size = os.path.getsize(file_path) / 1024  # KB
                print(f"  {os.path.basename(file_path)} ({file_size:.1f} KB)")

if __name__ == "__main__":
    clean_fastml_files()

