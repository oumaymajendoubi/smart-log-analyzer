import streamlit as st
import pandas as pd
import joblib
from model.anomaly_detection import detect_anomalies
import plotly.express as px
import sys
sys.path.append(".")
from data.parse_logs import parse_logs

# -----------------------------------------------
# CONFIG DE LA PAGE
# -----------------------------------------------
st.set_page_config(
    page_title="Smart Log Analyzer",
    page_icon="🔍",
    layout="wide"
)

# -----------------------------------------------
# TITRE
# -----------------------------------------------
st.title("🔍 Smart Log Analyzer")
st.markdown("Analyse intelligente de fichiers logs avec détection automatique des erreurs.")
st.divider()

# -----------------------------------------------
# SIDEBAR — Upload du fichier
# -----------------------------------------------
st.sidebar.title("⚙️ Configuration")
uploaded_file = st.sidebar.file_uploader("📂 Charge ton fichier .log", type=["log", "txt"])
level_filter = st.sidebar.multiselect(
    "Filtrer par niveau",
    options=["INFO", "WARNING", "ERROR"],
    default=["INFO", "WARNING", "ERROR"]
)

# -----------------------------------------------
# CHARGEMENT DES DONNÉES
# -----------------------------------------------
if uploaded_file is not None:
    # Sauvegarder le fichier uploadé temporairement
    with open("data/uploaded.log", "wb") as f:
        f.write(uploaded_file.read())
    df = parse_logs("data/uploaded.log")
else:
    # Utiliser le fichier par défaut
    df = parse_logs("data/app.log")
    st.sidebar.info("💡 Fichier par défaut chargé : app.log")

# Appliquer le filtre niveau
df = df[df["level"].isin(level_filter)]

if df.empty:
    st.warning("⚠️ Aucun niveau sélectionné — coche au moins un filtre dans le menu de gauche.")
    st.stop()

# -----------------------------------------------
# CHARGER LE MODÈLE ML
# -----------------------------------------------
model = joblib.load("model/log_classifier.pkl")
vectorizer = joblib.load("model/vectorizer.pkl")

# Prédire la catégorie pour chaque ligne
X = vectorizer.transform(df["message"])
df["category"] = model.predict(X)

# -----------------------------------------------
# KPIs — MÉTRIQUES EN HAUT
# -----------------------------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("📄 Total lignes", len(df))
col2.metric("🚨 Erreurs", len(df[df["level"] == "ERROR"]))
col3.metric("⚠️ Warnings", len(df[df["level"] == "WARNING"]))
col4.metric("✅ Infos", len(df[df["level"] == "INFO"]))

st.divider()

# -----------------------------------------------
# GRAPHIQUES
# -----------------------------------------------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📊 Répartition par niveau")
    fig1 = px.pie(
        df,
        names="level",
        color="level",
        color_discrete_map={
            "ERROR": "#EF4444",
            "WARNING": "#F59E0B",
            "INFO": "#3B82F6"
        }
    )
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    st.subheader("🏷️ Catégories détectées par ML")
    fig2 = px.bar(
        df["category"].value_counts().reset_index(),
        x="category",
        y="count",
        color="category"
    )
    st.plotly_chart(fig2, use_container_width=True)

# Timeline
st.subheader("📈 Timeline des logs")
df["hour"] = pd.to_datetime(df["datetime"]).dt.floor("h")
timeline = df.groupby(["hour", "level"]).size().reset_index(name="count")
fig3 = px.line(
    timeline,
    x="hour",
    y="count",
    color="level",
    markers=True,
    color_discrete_map={
        "ERROR": "#EF4444",
        "WARNING": "#F59E0B",
        "INFO": "#3B82F6"
    }
)
fig3.update_layout(xaxis_title="Heure", yaxis_title="Nombre de logs")
st.plotly_chart(fig3, use_container_width=True)
# -----------------------------------------------
# ALERTE SI TROP D'ERREURS
# -----------------------------------------------
from email_alert import send_alert

nb_errors = len(df[df["level"] == "ERROR"])
top_errors = df[df["level"] == "ERROR"]["message"].value_counts().head(3)

if nb_errors > 50:
    st.error(f"🚨 ALERTE : {nb_errors} erreurs détectées — inspection recommandée !")
elif nb_errors > 20:
    st.warning(f"⚠️ Attention : {nb_errors} erreurs détectées.")
else:
    st.success(f"✅ Tout semble normal : seulement {nb_errors} erreurs.")

# Formulaire email dans la sidebar
st.sidebar.divider()
st.sidebar.subheader("📧 Alertes Email")

receiver_email = st.sidebar.text_input("Email destinataire")

if st.sidebar.button("📤 Envoyer alerte"):
    if receiver_email:
        with st.spinner("Envoi en cours..."):
            result = send_alert(receiver_email, nb_errors, top_errors)
        if result is True:
            st.sidebar.success("✅ Email envoyé !")
        else:
            st.sidebar.error(f"❌ Erreur : {result}")
    else:
        st.sidebar.warning("Entre un email destinataire.")
# -----------------------------------------------
# TABLEAU COMPLET
# -----------------------------------------------
st.subheader("📋 Logs détaillés")
st.dataframe(
    df[["datetime", "level", "category", "message"]],
    use_container_width=True,
    height=400
)
# -----------------------------------------------
# DÉTECTION D'ANOMALIES
# -----------------------------------------------
st.divider()
st.subheader("🔍 Détection d'anomalies")

hourly = detect_anomalies(df)
anomalies = hourly[hourly["is_anomaly"] == True]

if len(anomalies) == 0:
    st.success("✅ Aucune anomalie détectée — comportement normal.")
else:
    st.error(f"🚨 {len(anomalies)} période(s) anormale(s) détectée(s) !")

    # Graphique anomalies
    import plotly.graph_objects as go

    fig_anomaly = go.Figure()

    # Ligne normale
    fig_anomaly.add_trace(go.Scatter(
        x=hourly["hour"],
        y=hourly["ERROR"],
        mode="lines+markers",
        name="Erreurs",
        line=dict(color="#3B82F6")
    ))

    # Points anomalies en rouge
    fig_anomaly.add_trace(go.Scatter(
        x=anomalies["hour"],
        y=anomalies["ERROR"],
        mode="markers",
        name="🚨 Anomalie",
        marker=dict(color="#EF4444", size=14, symbol="x")
    ))

    fig_anomaly.update_layout(
        xaxis_title="Heure",
        yaxis_title="Nombre d'erreurs",
        legend_title="Légende"
    )

    st.plotly_chart(fig_anomaly, use_container_width=True)

    # Tableau des anomalies
    st.markdown("**Détail des périodes anormales :**")
    st.dataframe(
        anomalies[["hour", "ERROR", "WARNING", "total", "anomaly_score"]]
        .sort_values("anomaly_score")
        .reset_index(drop=True),
        use_container_width=True
    )