# backend/app/services/feature_engineering.py
import pandas as pd
import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session

STABLE_START = '2017-01-01'
STABLE_END = '2018-08-31'

def build_weekly_features(db: Session) -> pd.DataFrame:
    """
    Reconstruit exactement le même dataset hebdomadaire que celui utilisé
    à l'entraînement (Section 7.8 du notebook), directement depuis PostgreSQL.
    Toute évolution de cette logique doit être répercutée ICI UNIQUEMENT,
    puis le modèle réentraîné en conséquence.
    """
    orders_df = pd.read_sql(text("""
        SELECT order_id, order_purchase_timestamp, total_payment_value
        FROM fact_orders
        WHERE order_purchase_timestamp BETWEEN :start AND :end
    """), db.bind, params={"start": STABLE_START, "end": STABLE_END})
    orders_df['order_purchase_timestamp'] = pd.to_datetime(orders_df['order_purchase_timestamp'])

    items_df = pd.read_sql(text("""
        SELECT order_purchase_timestamp, seller_id, product_id
        FROM fact_order_items
        WHERE order_purchase_timestamp BETWEEN :start AND :end
    """), db.bind, params={"start": STABLE_START, "end": STABLE_END})
    items_df['order_purchase_timestamp'] = pd.to_datetime(items_df['order_purchase_timestamp'])

    # --- Agrégation hebdomadaire du CA (identique à l'entraînement) ---
    weekly = (
        orders_df.set_index('order_purchase_timestamp').resample('W')
        .agg(revenue=('total_payment_value', 'sum'), n_orders=('order_id', 'count'))
        .reset_index().rename(columns={'order_purchase_timestamp': 'week'})
    )
    weekly = weekly.iloc[1:-1].reset_index(drop=True)
    weekly['week'] = weekly['week'].dt.to_period('W').dt.start_time

    # --- Features temporelles ---
    weekly['week_index'] = np.arange(len(weekly))
    weekly['week_of_year'] = weekly['week'].dt.isocalendar().week.astype(int)
    weekly['revenue_lag1'] = weekly['revenue'].shift(1)
    weekly['revenue_lag4'] = weekly['revenue'].shift(4)
    weekly['revenue_roll4'] = weekly['revenue'].shift(1).rolling(4).mean()
    weekly['n_orders_lag1'] = weekly['n_orders'].shift(1)
    weekly['month'] = weekly['week'].dt.month
    weekly['is_black_friday_period'] = weekly['month'].isin([11]).astype(int)

    # --- Activité de l'offre (décalée d'une semaine, comme validé sans fuite) ---
    supply = (
        items_df.assign(week=lambda d: d['order_purchase_timestamp'].dt.to_period('W').dt.start_time)
        .groupby('week').agg(n_active_sellers=('seller_id', 'nunique'), n_active_products=('product_id', 'nunique'))
        .reset_index()
    )
    weekly = weekly.merge(supply, on='week', how='left')
    weekly['n_active_sellers_lag1'] = weekly['n_active_sellers'].shift(1)
    weekly['n_active_products_lag1'] = weekly['n_active_products'].shift(1)

    return weekly.dropna().reset_index(drop=True)


FEATURE_COLS = ['week_index', 'week_of_year', 'revenue_lag1', 'revenue_lag4', 'revenue_roll4',
                 'n_orders_lag1', 'is_black_friday_period', 'n_active_sellers_lag1', 'n_active_products_lag1']