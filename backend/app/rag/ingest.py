# backend/app/rag/ingest.py
import os
import chromadb
from chromadb.utils import embedding_functions
from sqlalchemy import text
from app.database import SessionLocal

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "../../chroma_db")

embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)


def build_vector_store(limit: int = 10000):
    """Extrait les vrais commentaires textuels de PostgreSQL et les indexe dans ChromaDB."""
    print("🔄 Connexion à PostgreSQL pour extraire les vrais avis...")
    db = SessionLocal()

    try:
        # Récupération uniquement des avis avec un vrai commentaire texte
        query = text("""
            SELECT review_id, review_comment_message 
            FROM fact_reviews 
            WHERE review_comment_message IS NOT NULL 
              AND TRIM(review_comment_message) != ''
            LIMIT :limit
        """)
        results = db.execute(query, {"limit": limit}).fetchall()

        print(
            f"📦 {len(results):,} vrais commentaires textuels récupérés."
            " Initialisation de ChromaDB..."
        )

        client = chromadb.PersistentClient(path=CHROMA_PATH)

        if "olist_reviews" in [c.name for c in client.list_collections()]:
            client.delete_collection("olist_reviews")

        collection = client.create_collection(
            name="olist_reviews", embedding_function=embedding_fn
        )

        # Indexation par lots (batchs) de 1 000 pour la rapidité
        batch_size = 1000
        total = len(results)

        for i in range(0, total, batch_size):
            batch = results[i : i + batch_size]
            documents = [row.review_comment_message for row in batch]
            ids = [str(row.review_id) for row in batch]

            collection.add(documents=documents, ids=ids)
            print(f"⚡ Progression : {min(i + batch_size, total):,} / {total:,} indexés...")

        print(
            f"✅ Succès ! {total:,} vrais commentaires Kaggle ont été vectorisés dans ChromaDB."
        )

    except Exception as e:
        print(f"❌ Erreur lors de l'indexation : {e}")
    finally:
        db.close()


if __name__ == "__main__":
    build_vector_store(limit=10000)  # Indexation des 10 000 premiers commentaires réels