import pandas as pd
import glob
from clean_name_utils import clean_name

# 處理所有月份的CSV
for file in glob.glob('M*.csv'):
    df = pd.read_csv(file)
    df['clean_name'] = df['name'].apply(clean_name)
    df.to_csv(file.replace('.csv', '_clean.csv'), index=False)
    print(f'已處理: {file}') 