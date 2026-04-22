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
