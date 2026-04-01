from pymilvus import MilvusClient
from model.factory import load_config
from langchain_huggingface import HuggingFaceEmbeddings

class FinanceVectorStore:
    def __init__(self):
        self.config = load_config()
        self.client = MilvusClient(
            uri=f"http://{self.config['vector_db']['host']}:{self.config['vector_db']['port']}"
        )
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.config['embedding']['model_path']
        )

    def secure_search(self, query: str, dept: str, limit: int = 3):
        """
        带部门权限过滤的检索。
        """
        query_vector = self.embeddings.embed_query(query)
        
        # 利用 Milvus 的 filter 参数实现物理权限隔离
        results = self.client.search(
            collection_name=self.config['vector_db']['collection_name'],
            data=[query_vector],
            limit=limit,
            output_fields=["text", "dept"],
            filter=f"dept == '{dept}'"
        )
        
        return [hit["entity"]["text"] for hits in results for hit in hits]