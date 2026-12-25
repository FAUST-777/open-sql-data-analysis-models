import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
import glob

# 載入多語言BERT模型
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# 處理所有 *_clean.csv
for file in glob.glob('M*_clean.csv'):
    df = pd.read_csv(file)
    # 產生BERT向量
    embeddings = model.encode(df['clean_name'].astype(str).tolist())
    # KMeans分群（預設10群，可依需求調整）
    kmeans = KMeans(n_clusters=10, random_state=0)
    df['cluster'] = kmeans.fit_predict(embeddings)
    # 輸出分群結果
    out_file = file.replace('_clean.csv', '_bert_clustered.csv')
    df.to_csv(out_file, index=False)
    print(f'已分群: {file} -> {out_file}')
    # 顯示每群前5個商品名稱
    for i in range(10):
        print(f"\nCluster {i}:")
        print(df[df['cluster'] == i]['clean_name'].head(5).to_list()) 