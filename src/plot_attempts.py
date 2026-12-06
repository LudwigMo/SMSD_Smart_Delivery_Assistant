import csv
from pathlib import Path

import matplotlib.pyplot as plt


# 定义输入文件和图表输出目录。
# Eingabedatei und Ausgabeverzeichnis für Diagramme festlegen.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "data" / "attempts_export.csv"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "figures"


def main():
    """
    展示测试结果分布和有效的操作时长。
    Zeigt die Ergebnisverteilung und gültige Bearbeitungszeiten.
    """

    if not INPUT_FILE.exists():
        print("Bitte zuerst analyze_attempts.py ausführen.")
        return

    with INPUT_FILE.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:
        attempts = list(csv.DictReader(file))

    if not attempts:
        print("Keine Daten vorhanden.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 固定显示三种结果，即使某一类的数量为零。
    # Alle drei Ergebniskategorien anzeigen, auch bei Anzahl null.
    statuses = [
        "DELIVERED",
        "DELIVERED_TO_SAFE_PLACE",
        "NOT_DELIVERED",
    ]
    labels = [
        "Persönlich\nübergeben",
        "Genehmigt\nabgelegt",
        "Nicht\nzugestellt",
    ]
    counts = [
        sum(row["actual_status"] == status for row in attempts)
        for status in statuses
    ]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    bars = axes[0].bar(
        labels,
        counts,
        color=["#287D8E", "#69B3A2", "#DB8057"],
    )
    axes[0].bar_label(bars, padding=3)
    axes[0].set_title("Ergebnisse der Demo-Versuche")
    axes[0].set_ylabel("Anzahl der Versuche")
    axes[0].set_ylim(0, max(counts) + 1)
    axes[0].set_yticks(range(max(counts) + 2))

    # 跳过无效时长，保留原始记录顺序。
    # Ungültige Zeitwerte überspringen; Datensatzreihenfolge beibehalten.
    attempt_labels = []
    durations = []

    for index, row in enumerate(attempts, start=1):
        try:
            duration = float(row["processing_duration_seconds"])
        except (ValueError, TypeError):
            continue

        if duration < 0 or not float("-inf") < duration < float("inf"):
            continue

        attempt_labels.append(f"{index}: {row['package_id']}")
        durations.append(duration)

    if durations:
        bars = axes[1].bar(
            attempt_labels,
            durations,
            color="#287D8E",
        )
        axes[1].bar_label(bars, fmt="%.1f", padding=3)
        axes[1].set_ylim(0, max(durations) * 1.2 + 1)
    else:
        axes[1].text(
            0.5,
            0.5,
            "Keine gültigen Zeitwerte",
            ha="center",
            va="center",
            transform=axes[1].transAxes,
        )

    axes[1].set_title("Bearbeitungsdauer je Demo-Versuch")
    axes[1].set_xlabel("Versuch: Paketnummer")
    axes[1].set_ylabel("Sekunden")

    # 明确图中数据来自操作测试，而非真实配送。
    # Daten ausdrücklich als Bedienungstest statt reale Zustellung kennzeichnen.
    fig.text(
        0.5,
        0.02,
        "Demo-Bedienungstest; Dauer einschließlich Eingaben und Pausen.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))

    output_file = OUTPUT_DIR / "demo_attempts.png"
    fig.savefig(output_file, dpi=200)
    plt.close(fig)

    print(f"Diagramm gespeichert: {output_file}")


if __name__ == "__main__":
    main()