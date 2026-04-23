from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
collection_name = "semantic_cache"

if client.collection_exists(collection_name):
    client.delete_collection(collection_name)
    print(f"✅ Koleksi '{collection_name}' berhasil dihapus.")
else:
    print("ℹ️ Cache sudah kosong atau koleksi tidak ditemukan.")