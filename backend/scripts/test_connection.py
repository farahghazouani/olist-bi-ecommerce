# backend/scripts/test_connection.py
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

with engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM fact_orders"))
    print("Nombre de commandes :", result.scalar())

    result = conn.execute(text("SELECT COUNT(*) FROM fact_order_items"))
    print("Nombre d'items :", result.scalar())