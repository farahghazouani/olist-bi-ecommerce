# backend/app/agent/tools.py
import requests
from app.rag.search import search_customer_reviews

BASE_URL = "http://localhost:8000"


def get_kpi_summary():
    """Récupère les KPI globaux : nombre de commandes, CA total, panier moyen."""
    try:
        return requests.get(f"{BASE_URL}/api/kpi/summary").json()
    except Exception as e:
        return {"error": f"Impossible de contacter l'API KPI : {str(e)}"}


def get_revenue_by_month():
    """Récupère l'évolution du chiffre d'affaires mois par mois."""
    try:
        return requests.get(f"{BASE_URL}/api/kpi/revenue-by-month").json()
    except Exception as e:
        return {"error": f"Impossible de contacter l'API KPI : {str(e)}"}


def get_revenue_last_week():
    """Récupère le chiffre d'affaires réel de la dernière semaine complète connue."""
    try:
        return requests.get(f"{BASE_URL}/api/kpi/revenue-last-week").json()
    except Exception as e:
        return {"error": f"Impossible de contacter l'API KPI : {str(e)}"}


def get_top_categories(limit: int = 5):
    """Récupère les catégories de produits générant le plus de chiffre d'affaires."""
    try:
        return requests.get(
            f"{BASE_URL}/api/kpi/top-categories", params={"limit": limit}
        ).json()
    except Exception as e:
        return {"error": f"Impossible de contacter l'API KPI : {str(e)}"}


def forecast_next_week():
    """Prédit le chiffre d'affaires de la semaine prochaine."""
    try:
        return requests.get(f"{BASE_URL}/api/ml/forecast/next-week").json()
    except Exception as e:
        return {"error": f"Impossible de contacter l'API ML : {str(e)}"}


def classify_next_week():
    """Prédit si la semaine prochaine sera de performance Faible, Moyenne ou Forte."""
    try:
        return requests.get(f"{BASE_URL}/api/ml/classify/next-week").json()
    except Exception as e:
        return {"error": f"Impossible de contacter l'API ML : {str(e)}"}


def search_reviews(query: str):
    """Recherche dans les avis textuels laissés par les clients."""
    reviews = search_customer_reviews(query=query, n_results=5)
    if not reviews:
        return {"query": query, "retrieved_reviews": []}
    return {"query": query, "retrieved_reviews": reviews}


# Description des outils au format attendu par Ollama
TOOLS_SPEC = [
    {
        "type": "function",
        "function": {
            "name": "get_kpi_summary",
            "description": (
                "Récupère les indicateurs clés globaux : nombre total de"
                " commandes, chiffre d'affaires total, panier moyen."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_by_month",
            "description": (
                "Récupère l'évolution mensuelle du chiffre d'affaires, utile"
                " pour les questions de tendance/évolution."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_last_week",
            "description": (
                "Récupère le chiffre d'affaires RÉEL déjà réalisé la semaine dernière "
                "(pas une prévision). Utilise cet outil pour toute question sur "
                "le CA de 'la semaine dernière', 'la semaine précédente', 'cette semaine passée'."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_categories",
            "description": (
                "Récupère les catégories de produits les plus vendues en"
                " chiffre d'affaires."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Nombre de catégories à retourner",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "forecast_next_week",
            "description": (
                "Prédit le chiffre d'affaires attendu pour la semaine"
                " prochaine."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "classify_next_week",
            "description": (
                "Prédit si la performance commerciale de la semaine prochaine"
                " sera Faible, Moyenne ou Forte."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_reviews",
            "description": (
                "Recherche dans les commentaires et avis textuels des clients"
                " (qualitatif : problèmes de livraison, qualité produit,"
                " satisfaction)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "Mots-clés ou sujet à rechercher (ex: 'retard"
                            " livraison', 'produit cassé')"
                        ),
                    }
                },
                "required": ["query"],
            },
        },
    },
]

AVAILABLE_FUNCTIONS = {
    "get_kpi_summary": get_kpi_summary,
    "get_revenue_by_month": get_revenue_by_month,
    "get_revenue_last_week": get_revenue_last_week,
    "get_top_categories": get_top_categories,
    "forecast_next_week": forecast_next_week,
    "classify_next_week": classify_next_week,
    "search_reviews": search_reviews,
}