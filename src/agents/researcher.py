import re
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
from src.state import AgentState

def hyde_researcher_node(state: AgentState):
    print("\n" + "="*30)
    print("--- [AGENT A] HYBRID RETRIEVAL (VECTOR + SUBSTRING SWEEP) ---")
    
    # Gunakan llama3 (Atau llama3.2:1b jika kamu menggunakan Model Tiering)
    llm = ChatOllama(model="llama3", temperature=0) 
    
    keyword_prompt = f"""
    TUGAS: Ekstrak 2 KATA DASAR (Verb + Object) inti tindak pidana.
    
    ATURAN:
    - HANYA tindak pidana.
    - WAJIB dibungkus dalam kurung siku ganda, contoh: [[hina pemerintah]]
    - DILARANG memberikan penjelasan atau basa-basi.
    
    Pertanyaan: "{state['user_query']}"
    OUTPUT:
    """
    
    raw_output = llm.invoke(keyword_prompt).content.strip()
    
    # MENCARI POLA [[...]] MENGGUNAKAN REGEX
    match = re.search(r"\[\[(.*?)\]\]", raw_output)
    if match:
        found_keywords = match.group(1).strip()
    else:
        # Fallback jika LLM bandel tidak pakai kurung
        found_keywords = raw_output.split('\n')[-1]

    keywords = [k.strip() for k in re.split(r'\W+', found_keywords) if len(k) >= 3]
    
    # --- PRAGMATIC STEMMER (Tetap dipertahankan) ---
    stem_map = {"penghinaan": "hina", "menghina": "hina", "pencurian": "curi", "mencuri": "curi", "perzinahan": "zina"}
    keywords = [stem_map.get(k, k) for k in keywords]
    
    print(f"LOG: LLM Raw Output: {raw_output}")
    print(f"LOG: Lexical Roots Terpilih -> {keywords}")

    client = QdrantClient(url="http://localhost:6333")
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    base_filter = [rest.FieldCondition(key="metadata.section", match=rest.MatchValue(value="batang_tubuh"))]

    print("⏳ Menarik data via Vector Similarity...")
    vector_store = QdrantVectorStore(client=client, collection_name="regulatory_laws", embedding=embeddings)
    try:
        vector_results = vector_store.search(
            state['user_query'], 
            search_type="similarity", 
            k=15, 
            filter=rest.Filter(must=base_filter)
        )
        vector_context = [doc.metadata.get("parent_full_text", doc.page_content) for doc in vector_results]
    except Exception as e:
        print(f"⚠️ Vector search error: {e}")
        vector_context = []

    print("⏳ Menarik data via Python Lexical Substring (Anti-Tokenizer Wall)...")
    lexical_context = []
    if keywords:
        all_docs, _ = client.scroll(
            collection_name="regulatory_laws",
            scroll_filter=rest.Filter(must=base_filter),
            limit=1500, # Batas aman memory sweep
            with_payload=True
        )
        for record in all_docs:
            text = record.payload.get("page_content", "").lower()
            # Substring match (Akurat 100% menembus variasi imbuhan)
            if all(kw in text for kw in keywords):
                full_text = record.payload.get("metadata", {}).get("parent_full_text", record.payload.get("page_content", ""))
                lexical_context.append(full_text)

    # Menggabungkan hasil
    context = []
    for doc in vector_context + lexical_context:
        if doc not in context: 
            context.append(doc)
    
    print(f"LOG: Mengirim {len(context[:25])} pasal utuh.")
    return {"context": context[:25]}