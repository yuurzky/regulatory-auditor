from ragas.testset.generator import TestsetGenerator
from ragas.testset.evolutions import simple, reasoning, multi_context
from langchain_ollama import ChatOllama, OllamaEmbeddings

def generate_legal_testset(documents):
    generator_llm = ChatOllama(model="llama3")
    generator_embed = OllamaEmbeddings(model="nomic-embed-text")

    generator = TestsetGenerator.from_langchain(
        generator_llm, generator_llm, generator_embed
    )

    # Buat 50 pertanyaan otomatis dari PDF kamu
    testset = generator.generate_with_langchain_docs(
        documents, 
        test_size=50,
        distributions={simple: 0.5, reasoning: 0.25, multi_context: 0.25}
    )
    
    testset.to_pandas().to_csv("data/synthetic_ground_truth.csv")
    print("🚀 Synthetic Ground Truth generated!")