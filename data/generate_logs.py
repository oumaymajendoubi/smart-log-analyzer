import random
import os
from datetime import datetime, timedelta

LOG_LEVELS = ["INFO", "WARNING", "ERROR"]

MESSAGES = {
    "INFO": [
        "User logged in successfully",
        "Database connection established",
        "Server started on port 8080",
        "Cache refreshed successfully",
        "Scheduled task completed",
    ],
    "WARNING": [
        "High memory usage detected: 85%",
        "Response time is slow: 2300ms",
        "Disk space below 20%",
        "Retry attempt 2 of 3",
        "Deprecated API endpoint called",
    ],
    "ERROR": [
        "Database connection failed",
        "Authentication error: invalid token",
        "Network timeout after 30s",
        "Null pointer exception in UserService",
        "Failed to write to disk: permission denied",
        "Payment gateway unreachable",
        "Out of memory error",
    ],
}

def generate_logs(nb_lignes=500, output_path="data/app.log"):
    start_time = datetime.now() - timedelta(days=7)
    lines = []
    for i in range(nb_lignes):
        current_time = start_time + timedelta(seconds=i * 10)
        timestamp = current_time.strftime("%Y-%m-%d %H:%M:%S")
        level = random.choices(
            LOG_LEVELS,
            weights=[60, 25, 15]
        )[0]
        message = random.choice(MESSAGES[level])
        line = f"{timestamp} [{level}] {message}"
        lines.append(line)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        f.write("\n".join(lines))
    print(f"✅ Fichier généré : {output_path}")
    print(f"   Total lignes   : {nb_lignes}")

if __name__ == "__main__":
    generate_logs()