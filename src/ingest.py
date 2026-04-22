from qdrant_client import QdrantClient
from langchain_qdrant import QdrantVectorStore
from langchain_ollama import OllamaEmbeddings
from src.utils.splitter import LegalPrecisionSplitter
import os

def run_precision_ingest(file_path, collection_name="regulatory_laws"):
    if not os.path.exists(file_path):
        print(f"File {file_path} tidak ditemukan!")
        return

    print(f"--- [INGEST] STARTING PRECISION INGESTION FOR {file_path} ---")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # 1. Split berdasarkan Pasal & Ayat
    splitter = LegalPrecisionSplitter()
    docs = splitter.split_legal_text(text)

    # 2. Inisialisasi Embeddings & Client
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    client = QdrantClient(url="http://localhost:6333")

    # 3. Nuke collection lama untuk akurasi metadata
    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)
    
    # 4. Create & Ingest
    vector_store = QdrantVectorStore.from_documents(
        docs,
        embeddings,
        url="http://localhost:6333",
        collection_name=collection_name,
    )
    print(f"✅ Berhasil ingest {len(docs)} unit hukum (Pasal/Ayat) ke Qdrant.")

if __name__ == "__main__":
    # Pastikan file .txt sudah bersih dari header/footer PDF yang mengganggu
    run_precision_ingest("data/kuhp_baru.txt")