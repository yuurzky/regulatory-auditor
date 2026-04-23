import re
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
from src.state import AgentState

def hyde_researcher_node(state: AgentState):
    print("\n" + "="*30)
    print("--- [AGENT A] HYBRID RETRIEVAL (VECTOR + LEXICAL) ---")
    llm = ChatOllama(model="llama3.2:1b", temperature=0)
    
    keyword_prompt = f"""
    TUGAS: Ekstrak MAKSIMAL 2 KATA KUNCI (Kata Kerja + Objek) yang merupakan inti TINDAK PIDANA.
    
    ATURAN MUTLAK:
    1. HANYA ekstrak tindakan kriminalnya.
    2. ABAIKAN opini dan konsep abstrak (contoh: kebebasan, berpendapat, membatasi, demokrasi).
    3. ABAIKAN kata keterangan (contoh: apakah, dalam, kuhp, baru).
    4. Ubah menjadi KATA DASAR.
    
    CONTOH 1: "Apakah penghinaan terhadap pemerintah dalam KUHP baru membatasi kebebasan berpendapat?" -> hina pemerintah
    CONTOH 2: "Hukuman untuk pelaku perzinahan di luar nikah" -> zina
    CONTOH 3: "Pasal tentang pencurian uang negara" -> curi negara
    
    Pertanyaan: "{state['user_query']}"
    OUTPUT HANYA KATA KUNCI:
    """
    raw_output = llm.invoke(keyword_prompt).content.strip()
    keywords_str = raw_output.split('\n')[-1].replace("Output:", "").strip().lower()
    keywords = [k.strip() for k in re.split(r'\W+', keywords_str) if len(k) >= 3]
    
    # --- PRAGMATIC STEMMER (Mencegah Mismatch) ---
    stem_map = {"penghinaan": "hina", "menghina": "hina", "pencurian": "curi", "mencuri": "curi", "pembunuhan": "bunuh", "penganiayaan": "aniaya", "perzinahan": "zina"}
    keywords = [stem_map.get(k, k) for k in keywords]
    # ---------------------------------------------
    
    print(f"LOG: Lexical Roots (Akar Kata Terkoreksi) -> {keywords}")

    client = QdrantClient(url="http://localhost:6333")
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    legal_filter = rest.Filter(
        must=[rest.FieldCondition(key="metadata.section", match=rest.MatchValue(value="batang_tubuh"))]
    )

    print("⏳ Menarik data via Vector Similarity...")
    vector_store = QdrantVectorStore(client=client, collection_name="regulatory_laws", embedding=embeddings)
    try:
        vector_results = vector_store.search(state['user_query'], search_type="similarity", k=15, filter=legal_filter)
        vector_context = [doc.metadata.get("parent_full_text", doc.page_content) for doc in vector_results]
    except Exception as e:
        print(f"⚠️ Vector search error: {e}")
        vector_context = []

    print("⏳ Menarik data via Lexical Sweep (String Match)...")
    all_docs, _ = client.scroll(
        collection_name="regulatory_laws",
        scroll_filter=legal_filter,
        limit=1000, 
        with_payload=True
    )

    lexical_context = []
    if keywords:
        lexical_conditions = base_filter.copy()
        for kw in keywords:
            lexical_conditions.append(rest.FieldCondition(key="page_content", match=rest.TextMatch(text=kw)))
            
        lexical_docs, _ = client.scroll(
            collection_name="regulatory_laws",
            scroll_filter=rest.Filter(must=lexical_conditions),
            limit=15,
            with_payload=True
        )
        lexical_context = [record.payload.get("metadata", {}).get("parent_full_text", record.payload.get("page_content", "")) for record in lexical_docs]

    context = []
    for doc in vector_context + lexical_context:
        if doc not in context: context.append(doc)
    
    context = context[:25] 

    print(f"LOG: Mengirim {len(context)} pasal utuh (Vector: {len(vector_context)}, Lexical: {len(lexical_context)}).")
    
    retrieved_pasal = [re.search(r"Pasal\s+\d+", c, re.IGNORECASE).group() for c in context if re.search(r"Pasal\s+\d+", c, re.IGNORECASE)]
    print(f"DEBUG CCTV [AGENT A]: Pasal yang ditarik -> {list(set(retrieved_pasal))}")
    
    return {"context": context}