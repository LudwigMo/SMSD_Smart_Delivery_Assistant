import csv
import math
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean


# 定义导出数据和特征文件的路径。
# Pfade für exportierte Daten und Merkmalsdatei festlegen.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "data" / "attempts_export.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "attempt_features.csv"


def main():
    """
    从已完成的投递尝试中提取描述性特征。
    Extrahiert beschreibende Merkmale abgeschlossener Zustellversuche.
    """

    if not INPUT_FILE.exists():
        print("Bitte zuerst analyze_attempts.py ausführen.")
        return

    with INPUT_FILE.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:
        attempts = list(csv.DictReader(file))

    valid_rows = []
    skipped = 0

    # 校验时间、时长和结果，避免无效数据进入特征计算。
    # Zeit, Dauer und Ergebnis vor der Merkmalsberechnung prüfen.
    for row in attempts:
        try:
            start = datetime.fromisoformat(row["started_at"])
            end = datetime.fromisoformat(row["confirmed_at"])
            duration = float(row["processing_duration_seconds"])

            if start.utcoffset() is None or end.utcoffset() is None:
                raise ValueError("Zeitzone fehlt.")

            if end < start or not math.isfinite(duration) or duration < 0:
                raise ValueError("Ungültige Zeit oder Dauer.")

            if row["actual_status"] not in (
                "DELIVERED",
                "DELIVERED_TO_SAFE_PLACE",
                "NOT_DELIVERED",
            ):
                raise ValueError("Unbekannter Status.")

        except (ValueError, TypeError, KeyError):
            skipped += 1
            continue

        valid_rows.append((end, start, duration, row))

    # 按完成时间排序，使前一次特征只使用先完成的记录。
    # Nach Abschlusszeit sortieren, damit vorherige Werte zeitlich davor liegen.
    valid_rows.sort(key=lambda item: (item[0], item[3]["attempt_id"]))

    features = []
    durations = []

    for end, start, duration, row in valid_rows:
        start_utc = start.astimezone(timezone.utc)

        # 第一次没有历史值，使用空值而不是零。
        # Beim ersten Versuch fehlt ein Vorwert; leer statt null Sekunden.
        previous_duration = durations[-1] if durations else None

        # 描述性滚动均值包含当前记录，最多使用最近三次。
        # Beschreibender gleitender Mittelwert inklusive aktuellem Versuch.
        durations.append(duration)
        rolling_mean = mean(durations[-3:])

        features.append(
            {
                "attempt_id": row["attempt_id"],
                "package_id": row["package_id"],
                "started_at": row["started_at"],
                "confirmed_at": row["confirmed_at"],
                "hour_utc": start_utc.hour, #开始操作的UTC小时
                "weekday_utc": start_utc.weekday(), #星期：周一为0，周日为6
                "actual_status": row["actual_status"],
                "failed_attempt": int( #未送达为1，成功为0
                    row["actual_status"] == "NOT_DELIVERED"
                ),
                "processing_duration_seconds": duration, #前一次已完成尝试的时长；第一次为空
                "previous_duration_seconds": previous_duration, #包含当前记录的最近最多3次平均时长
                "rolling_mean_3_seconds": round(rolling_mean, 3),
            }
        )

    if not features:
        print("Keine gültigen Datensätze für die Merkmalsberechnung.")
        return

    with OUTPUT_FILE.open(
        mode="w",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(features[0].keys()),
        )
        writer.writeheader()
        writer.writerows(features)

    print(f"\nMerkmalszeilen: {len(features)}")
    print(f"Übersprungene Datensätze: {skipped}")
    print(f"Merkmalsdatei gespeichert: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()