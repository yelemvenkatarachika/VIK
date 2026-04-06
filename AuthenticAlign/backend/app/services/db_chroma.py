import chromadb
from chromadb.utils import embedding_functions

# Initialize Persistent Client (or ephemeral based on need)
# For this diagnostic app, Ephemeral client is fine, but we will strictly use the ChromaDB DB instance
client = chromadb.Client()

# Utilize SBERT (all-MiniLM-L6-v2) natively supported by Chroma
ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

def setup_chromadb(collection_name: str, jd_sentences: list):
    """Stores JD Sentences as vector embeddings in ChromaDB."""
    try:
         client.delete_collection(name=collection_name)
    except Exception:
         pass
    
    collection = client.create_collection(
        name=collection_name, 
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"} # Enforce Cosine Similarity metric
    )
    
    if jd_sentences:
        ids = [f"jd_sent_{i}" for i in range(len(jd_sentences))]
        collection.add(
            documents=jd_sentences,
            ids=ids
        )
    return collection

def query_chromadb(collection_name: str, query_texts: list, n_results: int = 1):
    """Matches CV bullets against JD vectors."""
    collection = client.get_collection(name=collection_name, embedding_function=ef)
    results = collection.query(
        query_texts=query_texts,
        n_results=n_results
    )
    return results
