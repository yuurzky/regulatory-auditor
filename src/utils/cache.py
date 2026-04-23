from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
from langchain_ollama import OllamaEmbeddings
import json

class SemanticCache:
    def __init__(self):
        self.client = QdrantClient(url="http://localhost:6333")
        self.collection_name = "semantic_cache"
        self.embeddings = OllamaEmbeddings(model="nomic-embed-text")
        
        # Buat koleksi cache jika belum ada
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=rest.VectorParams(size=768, distance=rest.Distance.COSINE) # Ukuran vector nomic
            )

    def check_cache(self, query: str, threshold: float = 0.95):
        query_vector = self.embeddings.embed_query(query)
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=1,
            score_threshold=threshold
        )
        if results:
            print(f"⚡ CACHE HIT! Skor kemiripan: {results[0].score:.4f}")
            return json.loads(results[0].payload["final_report"])
        return None

    def save_to_cache(self, query: str, final_report: dict):
        query_vector = self.embeddings.embed_query(query)
        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                rest.PointStruct(
                    id=hash(query) % ((1<<63)-1), # Simple hash ID
                    vector=query_vector,
                    payload={"query": query, "final_report": json.dumps(final_report)}
                )
            ]
        )

semantic_cache = SemanticCache()