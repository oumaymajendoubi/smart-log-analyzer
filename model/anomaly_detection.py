import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

def detect_anomalies(df):
    """
    Détecte les anomalies dans les logs en se basant
    sur la fréquence des erreurs par heure.
    """

    # -----------------------------------------------
    # ÉTAPE 1 : Créer les features
    # -----------------------------------------------
    # Grouper les logs par heure et compter par niveau
    df["hour"] = pd.to_datetime(df["datetime"]).dt.floor("h")

    hourly = df.groupby(["hour", "level"]).size().unstack(fill_value=0)

    # S'assurer que les colonnes existent
    for col in ["ERROR", "WARNING", "INFO"]:
        if col not in hourly.columns:
            hourly[col] = 0

    hourly = hourly[["ERROR", "WARNING", "INFO"]].reset_index()

    # Ajouter le total
    hourly["total"] = hourly["ERROR"] + hourly["WARNING"] + hourly["INFO"]

    # Ratio erreurs / total
    hourly["error_ratio"] = hourly["ERROR"] / (hourly["total"] + 1)

    # -----------------------------------------------
    # ÉTAPE 2 : Entraîner Isolation Forest
    # -----------------------------------------------
    features = hourly[["ERROR", "WARNING", "error_ratio", "total"]]

    model = IsolationForest(
        contamination=0.1,  # On suppose 10% de données anormales
        random_state=42
    )

    # -1 = anomalie, 1 = normal
    hourly["anomaly"] = model.fit_predict(features)
    hourly["is_anomaly"] = hourly["anomaly"] == -1

    # Score d'anomalie (plus c'est négatif, plus c'est bizarre)
    hourly["anomaly_score"] = model.decision_function(features)

    return hourly