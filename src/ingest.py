import os
import re
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.utils.splitter import LegalPrecisionSplitter
from langchain_qdrant import QdrantVectorStore
from langchain_ollama import OllamaEmbeddings
from qdrant_client import QdrantClient
from langchain_core.documents import Document as LCDocument
from qdrant_client.http import models as rest

def run_precision_ingest(file_path, collection_name="regulatory_laws"):
    print("\n" + "="*50)
    print(f"🚀 MEMULAI PROSES INGEST: {file_path}")
    print("="*50)

    # Cek Eksistensi File
    if not os.path.exists(file_path):
        print(f"❌ ERROR KRITIKAL: File '{file_path}' tidak ditemukan di sistem!")
        print("Pastikan nama file dan foldernya benar (huruf besar/kecil berpengaruh).")
        return

    # STEP 1: Load PDF
    print("⏳ [1/5] Memuat file PDF...")
    try:
        loader = PyPDFLoader(file_path)
        pages = loader.load()
        full_text = "\n".join([page.page_content for page in pages])
        print(f"✅ PDF berhasil dimuat. Total karakter awal: {len(full_text)}")
    except Exception as e:
        print(f"❌ Gagal memuat PDF: {e}")
        return

    if len(full_text.strip()) == 0:
        print("❌ ERROR: Teks kosong. Apakah ini PDF hasil scan (gambar)?")
        return

    # STEP 2: Isolasi Batang Tubuh
    print("⏳ [2/5] Mengisolasi Batang Tubuh (Menghapus Penjelasan)...")
    
    pattern_penjelasan = r'(?i)PENJELASAN[\s\n]+ATAS[\s\n]+UNDANG'
    match = re.search(pattern_penjelasan, full_text)
    if match:
        full_text = full_text[:match.start()]
        print("✅ Bagian Penjelasan berhasil dihapus.")
        print(f"Karakter setelah isolasi: {len(full_text)}")
    else:
        print("⚠️ Peringatan: Bagian 'Penjelasan' tidak ditemukan. Pastikan format PDF sesuai standar UU.")
        print("Proses tetap dilanjutkan dengan teks penuh, tapi hasil mungkin kurang akurat.")


    # STEP 3: Split per Pasal
    print("⏳ [3/5] Memecah Teks per Pasal (Logical Splitting)...")
    splitter = LegalPrecisionSplitter()
    logical_docs = splitter.split_legal_text(full_text)
    print(f"✅ Ditemukan {len(logical_docs)} pasal utuh.")

    if len(logical_docs) == 0:
        print("❌ ERROR: Splitter gagal menemukan format 'Pasal X'. Cek isi teks PDF-mu.")
        return

    # STEP 4: Safety Chunking (Mencegah Error Ollama 400 Context Length)
    print("⏳ [4/5] Menerapkan Safety Splitting untuk Embedding...")
    child_splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
    final_chunks = []
    
    for doc in logical_docs:
        if len(doc.page_content) > 1500:
            sub_chunks = child_splitter.split_text(doc.page_content)
            for sub in sub_chunks:
                final_chunks.append(LCDocument(
                    page_content=sub,
                    metadata={**doc.metadata, "parent_full_text": doc.page_content}
                ))
        else:
            final_chunks.append(LCDocument(
                page_content=doc.page_content,
                metadata={**doc.metadata, "parent_full_text": doc.page_content}
            ))
    print(f"✅ Teks dipecah menjadi {len(final_chunks)} chunks aman.")

    # STEP 5: Simpan ke Qdrant
    print("⏳ [5/5] Menyimpan ke Qdrant Vector DB...")
    try:
        embeddings = OllamaEmbeddings(model="nomic-embed-text")
        client = QdrantClient(url="http://localhost:6333")

        if client.collection_exists(collection_name):
            client.delete_collection(collection_name)
            print(f"🗑️ Koleksi lama '{collection_name}' dihapus.")

        vector_store = QdrantVectorStore.from_documents(
            documents=final_chunks,
            embedding=embeddings,
            url="http://localhost:6333",
            collection_name=collection_name,
        )

        client.create_payload_index(
            collection_name=collection_name,
            field_name="page_content",
            field_schema=rest.TextIndexParams(
                type="text",
                tokenizer=rest.TokenizerType.WORD,
                min_token_len=3,
                max_token_len=15,
                lowercase=True,
            )
        )
        print("✅ Full-Text Payload Index berhasil dibuat di Qdrant.")

        print("="*50)
        print(f"🎉 INGEST SUKSES! {len(final_chunks)} data berhasil dikirim ke database.")
        print("="*50)
    except Exception as e:
        print(f"❌ Gagal menyimpan ke Qdrant: {e}")

# PENTING: Blok ini yang mengeksekusi script saat dijalankan di terminal
if __name__ == "__main__":
    # Ganti string di bawah ini jika nama file PDF kamu berbeda
    TARGET_PDF = "data/UU Nomor 1 Tahun 2023.pdf" 
    run_precision_ingest(TARGET_PDF)