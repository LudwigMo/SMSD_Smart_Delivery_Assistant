import csv
import sqlite3
from collections import Counter
from datetime import datetime
from statistics import mean

from storage import DB_FILE


def main():
    """
    导出投递记录，并计算基础指标。
    Exportiert Zustellversuche und berechnet grundlegende Kennzahlen.
    """

    if not DB_FILE.exists():
        print("Keine Datenbank gefunden.")
        return

    # 以只读方式读取数据库，避免修改原始记录。
    # Datenbank schreibgeschützt öffnen, um Originaldaten zu erhalten.
    database_uri = DB_FILE.resolve().as_uri() + "?mode=ro"

    with sqlite3.connect(database_uri, uri=True) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT *
            FROM delivery_attempts
            ORDER BY started_at
            """
        ).fetchall()

    if not rows:
        print("Keine Zustellversuche vorhanden.")
        return

    attempts = [dict(row) for row in rows]
    durations = []

    for attempt in attempts:
        # 从开始与确认时间计算处理时长，单位为秒。
        # Bearbeitungsdauer aus Beginn und Bestätigung in Sekunden berechnen.
        try:
            start = datetime.fromisoformat(attempt["started_at"])
            end = datetime.fromisoformat(attempt["confirmed_at"])

            if start.utcoffset() is None or end.utcoffset() is None:
                raise ValueError("Zeitzone fehlt.")

            duration = (end - start).total_seconds()

            if duration < 0:
                raise ValueError("Negative Dauer.")

        except (ValueError, TypeError):
            attempt["processing_duration_seconds"] = None
        else:
            attempt["processing_duration_seconds"] = round(duration, 3)
            durations.append(duration)

    # 导出为单独的CSV文件，保留数据库原始数据。
    # In eine separate CSV-Datei exportieren; Originaldaten bleiben erhalten.
    export_file = DB_FILE.parent / "attempts_export.csv"

    with export_file.open(
        mode="w",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(attempts[0].keys()),
        )
        writer.writeheader()
        writer.writerows(attempts)

    # 当面交付与授权放置均计为成功完成。
    # Persönliche Übergabe und genehmigte Ablage zählen als erfolgreich.
    counts = Counter(
        attempt["actual_status"] for attempt in attempts
    )

    successful = (
        counts["DELIVERED"]
        + counts["DELIVERED_TO_SAFE_PLACE"]
    )
    failed = counts["NOT_DELIVERED"]
    completed = successful + failed
    unknown = len(attempts) - completed

    print("\n--- Auswertung der Demo-Zustellversuche ---")
    print(f"Gespeicherte Versuche: {len(attempts)}")
    print(f"Persönlich zugestellt: {counts['DELIVERED']}")
    print(f"Genehmigt abgelegt: {counts['DELIVERED_TO_SAFE_PLACE']}")
    print(f"Nicht zugestellt: {failed}")

    if completed:
        success_rate = successful / completed * 100
        print(f"Erfolgsquote abgeschlossener Versuche: {success_rate:.1f} %")

    if unknown:
        print(f"Unbekannte Statuswerte: {unknown}")

    if durations:
        print(
            "Mittlere Bearbeitungsdauer: "
            f"{mean(durations):.2f} Sekunden"
        )

    print(f"Ungültige Zeitangaben: {len(attempts) - len(durations)}")
    print(f"\nCSV exportiert: {export_file}")
    print("Hinweis: Demo-Daten, keine reale Zustellstatistik.")


if __name__ == "__main__":
    main()