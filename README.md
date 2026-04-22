# ⚖️ Agentic Regulatory Auditor (Precision Mode)

Sistem Audit Hukum berbasis **Multi-Agent RAG** yang dirancang khusus untuk membedah UU No. 1 Tahun 2023 (KUHP Baru) dengan akurasi tinggi. Menggunakan teknik **HyDE**, **Legal Article Splitting**, dan **Re-ranking**.

## 🚀 Fitur Utama
* **Privacy Guard**: Redaksi otomatis data sensitif (Nama, Lokasi, Email) menggunakan Microsoft Presidio.
* **Precision Splitting**: Dokumen dipecah per-Pasal dan per-Ayat untuk akurasi referensi maksimal.
* **HyDE (Hypothetical Document Embeddings)**: Mentransformasi bahasa manusia menjadi bahasa hukum kaku untuk retrieval yang lebih tajam.
* **Legal Re-ranker**: Melakukan filter mendalam terhadap pasal-pasal yang ditarik sebelum dianalisis.
* **RAGAS Evaluation**: Metrik evaluasi otomatis (Faithfulness, Relevancy, Precision) menggunakan Llama 3.

## 🛠️ Tech Stack
* **Orchestration**: LangGraph, LangChain
* **LLM**: Ollama (Llama 3)
* **Vector DB**: Qdrant
* **Frontend**: Streamlit
* **Privacy**: Presidio Analyzer & Anonymizer

## 📦 Persiapan & Instalasi

### 1. Jalankan Infrastruktur (Docker)
Pastikan Docker sudah berjalan, lalu jalankan Qdrant dan Ollama:
```bash
docker-compose up -d
```
### 2. Setup Lingkungan Python
```bash
python -m venv .venv
source .venv/bin/activate  # atau .venv\Scripts\activate untuk Windows
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```
### 3. Persiapan Model Ollama
```bash
ollama pull llama3
ollama pull nomic-embed-text
```

## 📂 Cara Penggunaan

### 1. Ingest Data Hukum
Letakkan file teks peraturan di ```data/kuhp_baru.txt```, lalu jalankan proses pemecahan pasal:
```bash
python src/ingest.py
```

### 2. Jalankan Dashboard Audit
```bash
streamlit run app.py
```

## 📈 Alur Kerja Agen

 1. Privacy Guard: Menghapus data sensitif dari query.

 2. Web Searcher: Mencari konteks real-time (jika diperlukan).

 3. HyDE Researcher: Membayangkan bunyi pasal hukum dan mencari di Vector DB.

 4. Re-ranker: Memilih 3 pasal paling relevan dari kandidat yang ada.

 5. Compliance Agent: Melakukan analisis hukum mendalam.

 6. Critic Agent: Memvalidasi hasil analisis.

 7. Writer Agent: Mengemas laporan dalam format JSON.
