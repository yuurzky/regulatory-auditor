import streamlit as st
from src.main import app
from src.evaluator import run_ragas_metrics

st.set_page_config(page_title="Legal Auditor Pro", layout="wide")

if 'final_state' not in st.session_state:
    st.session_state.final_state = None

st.title("⚖️ Agentic Regulatory Auditor (Precision Mode)")

query = st.text_input("Masukkan pertanyaan hukum (misal: Penghinaan Pemerintah):")

if st.button("Jalankan Audit"):
    if query:
        with st.status("🧐 Menganalisis dengan HyDE & Re-ranker...") as status:
            config = {"configurable": {"thread_id": "audit_session_1"}}
            inputs = {"user_query": query, "context": [], "conflicts": []}
            
            # Streaming logs
            for output in app.stream(inputs, config=config):
                for key, value in output.items():
                    st.write(f"**Agent {key.upper()}** selesai.")
            
            # Ambil full state akhir
            st.session_state.final_state = app.get_state(config).values
            status.update(label="Analisis Selesai!", state="complete")

if st.session_state.final_state:
    state = st.session_state.final_state
    report = state.get("final_report", {})
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Hasil Audit")
        st.json(report)
    
    with col2:
        st.subheader("Konteks Hukum Ditemukan")
        for ctx in state.get("context", []):
            st.info(ctx)

    st.divider()
    if st.button("📊 Hitung Skor RAGAS"):
        with st.spinner("Mengevaluasi akurasi..."):
            # Placeholder ground truth dinamis (bisa dioptimasi nanti)
            ref = "Aturan hukum terkait subjek pertanyaan dalam UU No. 1 Tahun 2023."
            eval_df = run_ragas_metrics(state['user_query'], state['context'], str(report), ref)
            st.dataframe(eval_df)