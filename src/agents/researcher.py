from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from src.state import AgentState

def hyde_researcher_node(state: AgentState):
    print("--- [AGENT A] GENERATING HYDE & RETRIEVING ---")
    llm = ChatOllama(model="llama3", temperature=0)
    
    # 1. Generate Hypothetical Document (Bahasa Hukum)
    hyde_prompt = f"""
    Tuliskan bunyi pasal hukum pidana yang SANGAT MUNGKIN mengatur tentang: "{state['user_query']}".
    Gunakan terminologi formal KUHP (seperti: 'barang siapa', 'dipidana', 'kekuasaan umum').
    JANGAN sebutkan nomor pasal. Cukup substansi hukumnya saja.
    """
    hypothetical_answer = llm.invoke(hyde_prompt).content
    
    # 2. Vector Search menggunakan hasil HyDE
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    vector_store = QdrantVectorStore(
        client=QdrantClient(url="http://localhost:6333"),
        collection_name="regulatory_laws",
        embeddings=embeddings
    )
    
    # Ambil 15 kandidat (k agak besar karena akan di-rerank)
    results = vector_store.search(hypothetical_answer, search_type="mmr", k=15)
    context = [doc.page_content for doc in results]
    
    return {"context": context}