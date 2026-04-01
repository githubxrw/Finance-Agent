import os
import yaml
import sys
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))

sys.path.append(PROJECT_ROOT)

from pymilvus import MilvusClient
from langchain_huggingface import HuggingFaceEmbeddings

def load_config():
    config_path = os.path.join(PROJECT_ROOT, "config", "settings.yml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def main():
    print("\n" + "="*60)
    print("开始执行企业级数据入库 (ETL) 流程...")
    print("="*60)
    
    config = load_config()
    # 动态拼接数据文件的绝对路径
    data_path = os.path.join(PROJECT_ROOT, "data", "finance_corpus.json")
    
    if not os.path.exists(data_path):
        print(f"找不到数据文件 {data_path}，请先运行 generate_mock_data.py")
        return

    # 1. 加载生成的 JSON 数据
    with open(data_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
    print(f"成功读取 {len(raw_data)} 条原始金融业务数据。")

    # 2. 加载本地词向量模型
    print("\n正在加载本地 Embedding 模型 (BGE-small)...")
    embeddings_model = HuggingFaceEmbeddings(
        model_name=config['embedding']['model_path']
    )

    # 3. 连接 Milvus 并重建集合
    milvus_uri = f"http://{config['vector_db']['host']}:{config['vector_db']['port']}"
    print(f"\n连接 Milvus 数据库: {milvus_uri}")
    client = MilvusClient(uri=milvus_uri)
    collection_name = config['vector_db']['collection_name']

    if client.has_collection(collection_name=collection_name):
        print(f"发现旧集合 '{collection_name}'，正在清理...")
        client.drop_collection(collection_name=collection_name)

    print(f" 创建新集合 '{collection_name}'...")
    client.create_collection(
        collection_name=collection_name,
        dimension=512, 
        auto_id=True 
    )

    # 4. 批量文本向量化并插入数据库
    print(f"\n 正在将文本转化为向量并入库 (总计 {len(raw_data)} 条)，请耐心等待...")
    
    insert_batch = []
    batch_size = 100 # 每 100 条插入一次，提升性能
    total_inserted = 0
    
    for i, item in enumerate(raw_data):
        vector = embeddings_model.embed_query(item["text"])
        
        insert_batch.append({
            "vector": vector,
            "text": item["text"],
            "dept": item["dept"]
        })
        
        # 达到批次大小，执行一次插入
        if len(insert_batch) >= batch_size or i == len(raw_data) - 1:
            res = client.insert(
                collection_name=collection_name,
                data=insert_batch
            )
            total_inserted += res['insert_count']
            print(f"   -> 进度: 已成功入库 {total_inserted}/{len(raw_data)} 条...")
            insert_batch = [] # 清空批次缓存
            
    print("\n" + "="*60)
    print(f"ETL 流程圆满完成！共计 {total_inserted} 条带隔离标签的数据已就绪。")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()