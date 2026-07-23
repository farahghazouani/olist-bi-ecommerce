import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# 1. Charger les identifiants depuis le fichier .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL introuvable dans le fichier .env")

engine = create_engine(DATABASE_URL)

# 2. Emplacement de tes fichiers CSV
tables = {
    'fact_orders': 'data_exports/fact_orders.csv',
    'fact_order_items': 'data_exports/fact_order_items.csv',
    'dim_customers': 'data_exports/dim_customers.csv',
    'dim_products': 'data_exports/dim_products.csv',
    'dim_sellers': 'data_exports/dim_sellers.csv',
}

# 3. Injection dans PostgreSQL
for table_name, csv_path in tables.items():
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"✅ Table '{table_name}' chargée : {len(df)} lignes")
    else:
        print(f"⚠️ Fichier introuvable : {csv_path} (Pense à y placer ton CSV !)")