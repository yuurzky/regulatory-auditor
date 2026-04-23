from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
from langchain_qdrant import QdrantVectorStore
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document
import json

class SemanticCache:
    def __init__(self):
        self.client = QdrantClient(url="http://localhost:6333")
        self.collection_name = "semantic_cache"
        self.embeddings = OllamaEmbeddings(model="nomic-embed-text")
        self.vector_store = None
        self._ensure_collection()

    def _ensure_collection(self):
        """Memastikan koleksi ada dan vector_store terinisialisasi"""
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=rest.VectorParams(size=768, distance=rest.Distance.COSINE)
            )
        
        # Selalu re-inisialisasi vector_store agar sinkron dengan state DB
        self.vector_store = QdrantVectorStore(
            client=self.client,
            collection_name=self.collection_name,
            embedding=self.embeddings
        )

    def check_cache(self, query: str, threshold: float = 0.95):
        try:
            self._ensure_collection() # <--- Kunci perbaikan
            results = self.vector_store.similarity_search_with_score(query, k=1)
            
            if results:
                doc, score = results[0]
                if score >= threshold:
                    print(f"⚡ CACHE HIT! Skor: {score:.4f}")
                    return json.loads(doc.metadata["final_report"])
        except Exception as e:
            print(f"Cache Check Error: {e}")
        return None

    def save_to_cache(self, query: str, final_report: dict, filtered_context: list):
        try:
            self._ensure_collection()
            doc = Document(
                page_content=query,
                metadata={
                    "final_report": json.dumps(final_report),
                    "filtered_context": json.dumps(filtered_context) # Simpan teks pasal di sini
                }
            )
            self.vector_store.add_documents([doc])
        except Exception as e:
            print(f"Cache Save Error: {e}")

semantic_cache = SemanticCache()