# backend/app/routers/kpi.py
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter()


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    """KPI globaux pour le dashboard exécutif."""
    result = db.execute(
        text("""
        SELECT
            COUNT(*) AS total_orders,
            COALESCE(SUM(total_payment_value), 0) AS total_revenue,
            COALESCE(AVG(total_payment_value), 0) AS avg_order_value
        FROM fact_orders
    """)
    ).fetchone()

    return {
        "total_orders": result.total_orders,
        "total_revenue": round(float(result.total_revenue), 2),
        "avg_order_value": round(float(result.avg_order_value), 2),
    }


@router.get("/revenue-by-month")
def get_revenue_by_month(db: Session = Depends(get_db)):
    """CA mensuel pour le graphique d'évolution."""
    result = db.execute(
        text("""
        SELECT
            DATE_TRUNC('month', order_purchase_timestamp) AS month,
            SUM(total_payment_value) AS revenue
        FROM fact_orders
        GROUP BY month
        ORDER BY month
    """)
    ).fetchall()

    return [
        {
            "month": (
                str(row.month.date())
                if hasattr(row.month, "date")
                else str(row.month)[:10]
            ),
            "revenue": round(float(row.revenue), 2),
        }
        for row in result
    ]


@router.get("/revenue-last-week")
def get_revenue_last_week(db: Session = Depends(get_db)):
    """
    CA réel de la dernière semaine COMPLÈTE et FIABLE connue.
    Exclut la période de queue tronquée du dataset (après 2018-08-31),
    cohérent avec la fenêtre stable utilisée pour toute la modélisation ML.
    """
    result = db.execute(
        text("""
        SELECT
            DATE_TRUNC('week', order_purchase_timestamp) AS week,
            COALESCE(SUM(total_payment_value), 0) AS revenue,
            COUNT(*) AS n_orders
        FROM fact_orders
        WHERE order_purchase_timestamp < '2018-09-01'
        GROUP BY week
        ORDER BY week DESC
        LIMIT 1
    """)
    ).fetchone()

    if not result:
        return {"week": "N/A", "revenue": 0.0, "n_orders": 0}

    week_str = (
        str(result.week.date())
        if hasattr(result.week, "date")
        else str(result.week)[:10]
    )

    return {
        "week": week_str,
        "revenue": round(float(result.revenue), 2),
        "n_orders": result.n_orders,
    }


@router.get("/top-categories")
def get_top_categories(limit: int = 10, db: Session = Depends(get_db)):
    """Top catégories par CA."""
    result = db.execute(
        text("""
        SELECT product_category_name, SUM(price + freight_value) AS revenue
        FROM fact_order_items
        GROUP BY product_category_name
        ORDER BY revenue DESC
        LIMIT :limit
    """),
        {"limit": limit},
    ).fetchall()

    return [
        {
            "category": row.product_category_name,
            "revenue": round(float(row.revenue), 2),
        }
        for row in result
    ]