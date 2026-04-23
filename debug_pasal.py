from qdrant_client import QdrantClient
from qdrant_client.http import models

def cari_pasal_spesifik(nomor_pasal):
    print(f"🔍 Mencari Pasal {nomor_pasal} di Database Qdrant...")
    client = QdrantClient(url="http://localhost:6333")
    
    try:
        # Mencari persis berdasarkan metadata 'article'
        hasil, _ = client.scroll(
            collection_name="regulatory_laws",
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.article",
                        match=models.MatchValue(value=nomor_pasal)
                    )
                ]
            ),
            limit=5
        )
        
        if len(hasil) == 0:
            print(f"❌ FATAL ERROR: Pasal {nomor_pasal} TIDAK DITEMUKAN di database!")
            print("Penyebab: Regex Splitter mungkin gagal membacanya dari PDF.")
        else:
            print(f"✅ BINGO! Pasal {nomor_pasal} ADA di database. Berikut isinya:\n")
            for record in hasil:
                isi_teks = record.payload.get("page_content", "Teks kosong")
                print("-" * 40)
                print(isi_teks)
                print("-" * 40)
            print("\n⚠️ KESIMPULAN: Jika pasal ini ada, berarti model `nomic-embed-text` yang buta (gagal mencocokkan vektor).")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    cari_pasal_spesifik(240)