import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import sys
sys.path.append(".")
from data.parse_logs import parse_logs

# -----------------------------------------------
# ÉTAPE 1 : Charger les données
# -----------------------------------------------
df = parse_logs()

# On garde uniquement les ERROR et WARNING (les INFO sont peu intéressants)
df = df[df["level"] != "INFO"].copy()
print(f"✅ Données chargées : {len(df)} lignes (ERROR + WARNING)")

# -----------------------------------------------
# ÉTAPE 2 : Ajouter les labels (catégories)
# -----------------------------------------------
def label_message(message):
    msg = message.lower()
    if "database" in msg or "db" in msg:
        return "db_error"
    elif "auth" in msg or "token" in msg or "login" in msg:
        return "auth_error"
    elif "network" in msg or "timeout" in msg or "gateway" in msg:
        return "network_error"
    elif "memory" in msg or "disk" in msg or "permission" in msg:
        return "system_error"
    else:
        return "other"

df["category"] = df["message"].apply(label_message)

print("\n📊 Répartition des catégories :")
print(df["category"].value_counts())

# -----------------------------------------------
# ÉTAPE 3 : Transformer le texte en chiffres (TF-IDF)
# -----------------------------------------------
# Le modèle ML ne comprend pas le texte → on le convertit en vecteurs numériques
vectorizer = TfidfVectorizer(max_features=100)
X = vectorizer.fit_transform(df["message"])
y = df["category"]

print(f"\n✅ Texte vectorisé : {X.shape[0]} lignes x {X.shape[1]} features")

# -----------------------------------------------
# ÉTAPE 4 : Séparer train / test
# -----------------------------------------------
# 80% pour entraîner, 20% pour tester
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"   Entraînement : {X_train.shape[0]} lignes")
print(f"   Test         : {X_test.shape[0]} lignes")

# -----------------------------------------------
# ÉTAPE 5 : Entraîner le modèle
# -----------------------------------------------
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
print("\n✅ Modèle entraîné !")

# -----------------------------------------------
# ÉTAPE 6 : Évaluer le modèle
# -----------------------------------------------
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"\n🎯 Précision : {round(acc * 100, 2)}%")
print("\n📋 Rapport détaillé :")
print(classification_report(y_test, y_pred))

# -----------------------------------------------
# ÉTAPE 7 : Sauvegarder le modèle
# -----------------------------------------------
os.makedirs("model", exist_ok=True)
joblib.dump(model, "model/log_classifier.pkl")
joblib.dump(vectorizer, "model/vectorizer.pkl")
print("✅ Modèle sauvegardé dans model/")