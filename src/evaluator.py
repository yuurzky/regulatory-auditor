from ragas import evaluate, RunConfig # Tambahkan RunConfig
from ragas.metrics import faithfulness, answer_relevancy, context_precision
from langchain_ollama import ChatOllama, OllamaEmbeddings
from datasets import Dataset
import pandas as pd

# Inisialisasi Evaluator
eval_llm = ChatOllama(
    model="llama3", 
    base_url="http://localhost:11434",
    temperature=0, # Wajib 0 untuk evaluasi
    format="json"  # Paksa Ollama mode JSON jika mendukung
)
eval_embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url="http://localhost:11434")

def run_ragas_metrics(query, context_list, response, ground_truth=None):
    # Pastikan context tidak kosong agar tidak nan
    if not context_list:
        context_list = ["No context retrieved."]
    
    # Ground Truth dinamis sederhana jika tidak diinput
    if not ground_truth:
        ground_truth = "Informasi hukum terkait subjek yang ditanyakan."

    data = {
        "question": [query],
        "answer": [response],
        "contexts": [context_list],
        "reference": [ground_truth]
    }
    
    dataset = Dataset.from_dict(data)
    
    # Kunci stabilitas untuk Local LLM (Ollama)
    config = RunConfig(
        max_workers=1, 
        timeout=300, # 5 menit
    )

    try:
        result = evaluate(
            dataset=dataset,
            metrics=[faithfulness, answer_relevancy, context_precision],
            llm=eval_llm,
            embeddings=eval_embeddings,
            run_config=config
        )
        return result.to_pandas()
    except Exception as e:
        print(f"RAGAS Error: {e}")
        # Return empty dataframe dengan kolom yang benar jika error
        return pd.DataFrame([{ "faithfulness": 0.0, "answer_relevancy": 0.0, "context_precision": 0.0 }])