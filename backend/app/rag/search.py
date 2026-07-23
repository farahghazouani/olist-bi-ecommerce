# backend/app/rag/search.py
import os
import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "../../chroma_db")

embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)


def search_customer_reviews(query: str, n_results: int = 5) -> list[str]:
    """Recherche sémantique dans ChromaDB pour trouver les commentaires clients proches de la requête."""
    try:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        collection = client.get_collection(
            name="olist_reviews", embedding_function=embedding_fn
        )

        results = collection.query(query_texts=[query], n_results=n_results)

        # Récupère la liste des textes des commentaires trouvés
        documents = results.get("documents", [[]])[0]
        return documents
    except Exception as e:
        print(f"⚠️ Erreur lors de la recherche RAG : {e}")
        return []