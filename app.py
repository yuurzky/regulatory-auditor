import streamlit as st
import uuid
from src.main import app
from src.evaluator import run_ragas_metrics
from qdrant_client import QdrantClient

st.set_page_config(page_title="Legal Auditor Pro", layout="wide")

# Fitur Sidebar: Tombol untuk membersihkan Cache
st.sidebar.title("🛠️ Admin Tools")
if st.sidebar.button("🗑️ Clear Semantic Cache"):
    client = QdrantClient(url="http://localhost:6333")
    if client.collection_exists("semantic_cache"):
        client.delete_collection("semantic_cache")
        st.sidebar.success("Cache berhasil dibersihkan!")
    else:
        st.sidebar.info("Cache sudah bersih.")

if 'final_state' not in st.session_state:
    st.session_state.final_state = None

st.title("⚖️ Agentic Regulatory Auditor")

query = st.text_input("Masukkan pertanyaan hukum (misal: Penghinaan Pemerintah):")

# Inisialisasi status processing jika belum ada
if 'processing' not in st.session_state:
    st.session_state.processing = False

# Gunakan kolom sidebar atau flag untuk menonaktifkan tombol
btn_label = "⏳ Sedang Memproses..." if st.session_state.processing else "Jalankan Audit"

if st.button(btn_label, disabled=st.session_state.processing):
    if query:
        st.session_state.processing = True
        # Bersihkan state lama agar tidak tertimpa/terkontaminasi
        st.session_state.final_state = None 
        
        try:
            with st.status("🧐 Menganalisis...") as status:
                thread_id = str(uuid.uuid4())
                config = {"configurable": {"thread_id": thread_id}}
                inputs = {"user_query": query, "context": [], "filtered_context": [], "conflicts": []}
                
                for output in app.stream(inputs, config=config):
                    for key, value in output.items():
                        st.write(f"**Agent {key.upper()}** selesai.")
                
                st.session_state.final_state = app.get_state(config).values
                status.update(label="Analisis Selesai!", state="complete")
        finally:
            st.session_state.processing = False
            st.rerun() # Paksa refresh untuk menampilkan hasil terbaru

if st.session_state.final_state:
    state = st.session_state.final_state
    report = state.get("final_report", {})
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Hasil Audit")
        st.json(report)
    
    with col2:
        st.subheader("Konteks Hukum Terpilih")
        # Menampilkan filtered_context (hasil reranker) agar lebih akurat
        contexts = state.get("filtered_context", [])
        if not contexts:
            st.warning("Tidak ada pasal relevan yang dipilih oleh Reranker.")
        for ctx in contexts:
            st.info(ctx)

    st.divider()
    if st.button("📊 Hitung Skor RAGAS"):
        with st.spinner("Mengevaluasi akurasi..."):
            # Ground truth dinamis untuk evaluasi
            ref = "Aturan hukum terkait subjek pertanyaan dalam UU No. 1 Tahun 2023."
            eval_df = run_ragas_metrics(
                state['user_query'], 
                state.get('filtered_context', []), 
                str(report), 
                ref
            )
            st.dataframe(eval_df)