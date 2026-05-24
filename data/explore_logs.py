import pandas as pd
from parse_logs import parse_logs

def explore(df):

    print("=" * 45)
    print("        EXPLORATION DES DONNÉES")
    print("=" * 45)

    # 1. Vérifier les valeurs manquantes
    print("\n📋 Valeurs manquantes par colonne :")
    print(df.isnull().sum())

    # 2. Supprimer les doublons s'il y en a
    avant = len(df)
    df = df.drop_duplicates()
    apres = len(df)
    print(f"\n🧹 Doublons supprimés : {avant - apres}")

    # 3. Répartition des niveaux
    print("\n📊 Répartition des niveaux :")
    counts = df["level"].value_counts()
    total = len(df)
    for level, count in counts.items():
        pct = round(count / total * 100, 1)
        bar = "█" * (count // 10)
        print(f"  {level:<10} {count:>4} ({pct}%)  {bar}")

    # 4. Messages les plus fréquents
    print("\n🔁 Top 5 messages les plus fréquents :")
    top = df["message"].value_counts().head(5)
    for msg, count in top.items():
        print(f"  [{count:>3}x]  {msg}")

    # 5. Erreurs uniquement
    errors = df[df["level"] == "ERROR"]
    print(f"\n🚨 Erreurs uniquement ({len(errors)} lignes) :")
    print(errors["message"].value_counts())

    # 6. Période couverte
    print(f"\n📅 Période couverte :")
    print(f"  Du  : {df['datetime'].min()}")
    print(f"  Au  : {df['datetime'].max()}")

    print("\n✅ Exploration terminée — données propres et prêtes !")
    return df

if __name__ == "__main__":
    df = parse_logs()
    df = explore(df)