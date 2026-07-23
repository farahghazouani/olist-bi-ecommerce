# backend/app/rag/import_real_reviews.py
import os
import zipfile
import pandas as pd
from app.database import engine

ZIP_PATH = r"C:\Users\Farouha\Downloads\olist_order_reviews_dataset.csv.zip"
CSV_FILENAME = "olist_order_reviews_dataset.csv"


def import_kaggle_reviews_to_postgres():
    print(f"🔄 Lecture du fichier officiel Kaggle dans : {ZIP_PATH}...")

    if not os.path.exists(ZIP_PATH):
        print(f"❌ Fichier non trouvé à l'emplacement : {ZIP_PATH}")
        return

    try:
        # 1. Lecture du CSV depuis le ZIP
        with zipfile.ZipFile(ZIP_PATH, "r") as z:
            with z.open(CSV_FILENAME) as f:
                df = pd.read_csv(f)

        print(f"📦 {len(df):,} avis au total chargés depuis Kaggle.")

        # 2. Nettoyage des doublons
        df = df.drop_duplicates(subset=["review_id"])

        # 3. FILTRAGE : Suppression stricte des commentaires NULL ou vides
        df_clean = df[
            df["review_comment_message"].notna()
            & (df["review_comment_message"].astype(str).str.strip() != "")
        ]

        print(
            f"🧹 Nettoyage terminé : {len(df_clean):,} avis avec du texte conservés (sur {len(df):,})."
        )

        print("🛠️ Insertion dans PostgreSQL...")

        # 4. Insertion dans PostgreSQL
        df_clean.to_sql(
            "fact_reviews",
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=5000,
        )

        print(
            "✅ SUCCÈS ! La table 'fact_reviews' contient désormais uniquement des vrais commentaires textuels."
        )

    except Exception as e:
        print(f"❌ Erreur lors de l'importation : {e}")


if __name__ == "__main__":
    import_kaggle_reviews_to_postgres()