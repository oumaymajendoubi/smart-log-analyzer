import pandas as pd
import re

def parse_logs(log_path="data/app.log"):

    rows = []

    with open(log_path, "r") as f:
        for line in f:
            line = line.strip()

            # Format attendu : 2026-05-17 10:00:00 [ERROR] Some message
            match = re.match(
                r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}) \[(\w+)\] (.+)",
                line
            )

            if match:
                date    = match.group(1)
                time    = match.group(2)
                level   = match.group(3)
                message = match.group(4)

                rows.append({
                    "date":    date,
                    "time":    time,
                    "level":   level,
                    "message": message
                })

    # Créer le DataFrame
    df = pd.DataFrame(rows)

    # Convertir la date en vrai format datetime
    df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])

    print("✅ Logs parsés avec succès !")
    print(f"   Nombre de lignes : {len(df)}")
    print(f"\n--- Répartition par niveau ---")
    print(df["level"].value_counts())
    print(f"\n--- Aperçu des données ---")
    print(df.head(5))

    return df

if __name__ == "__main__":
    df = parse_logs()