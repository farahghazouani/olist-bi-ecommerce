from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import joblib

from app.database import get_db
from app.services.feature_engineering import build_weekly_features, FEATURE_COLS

router = APIRouter()

# Remonter à la racine "ecommerce" (4 niveaux)
BASE_DIR = Path(__file__).resolve().parents[3]
MODELS_DIR = BASE_DIR / "data_science" / "models"

# Chargement sécurisé des modèles
def safe_load(filename: str):
    filepath = MODELS_DIR / filename
    if filepath.exists():
        try:
            return joblib.load(filepath)
        except Exception as e:
            print(f"❌ Erreur lors du chargement de {filename}: {e}")
            return None
    print(f"⚠️ Fichier modèle introuvable : {filepath}")
    return None

forecast_model = safe_load("model_revenue_forecast_weekly.pkl")
classifier_model = safe_load("model_performance_classifier.pkl")
label_encoder = safe_load("label_encoder_performance.pkl")


@router.get("/forecast/next-week")
def predict_next_week(db: Session = Depends(get_db)):
    """Prévision du CA de la semaine suivant la dernière semaine connue en base."""
    if forecast_model is None:
        raise HTTPException(status_code=500, detail="Le modèle de prévision n'est pas chargé.")

    weekly = build_weekly_features(db)
    if weekly.empty:
        raise HTTPException(status_code=404, detail="Pas assez de données pour construire les features.")

    last_row = weekly.iloc[[-1]][FEATURE_COLS]
    prediction = forecast_model.predict(last_row)[0]

    return {
        "last_known_week": str(weekly.iloc[-1]['week'].date()),
        "predicted_next_week_revenue": round(float(prediction), 2),
        "based_on_weeks": len(weekly)
    }


@router.get("/classify/next-week")
def classify_next_week(db: Session = Depends(get_db)):
    """Classification de performance (Faible/Moyenne/Forte) prévue pour la semaine suivante."""
    if classifier_model is None or label_encoder is None:
        raise HTTPException(status_code=500, detail="Le modèle de classification ou son encodeur n'est pas disponible.")

    weekly = build_weekly_features(db)
    if weekly.empty:
        raise HTTPException(status_code=404, detail="Pas assez de données pour construire les features.")

    last_row = weekly.iloc[[-1]][FEATURE_COLS]

    pred_class_encoded = classifier_model.predict(last_row)[0]
    pred_class = label_encoder.inverse_transform([pred_class_encoded])[0]
    pred_proba = classifier_model.predict_proba(last_row)[0]

    return {
        "last_known_week": str(weekly.iloc[-1]['week'].date()),
        "predicted_performance": str(pred_class),
        "confidence": round(float(max(pred_proba)), 3)
    }