import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import storage


def main():
    """
    使用临时数据库检查数据校验，不修改原来的演示数据库。
    Prüft die Datenvalidierung mit einer temporären Datenbank,
    ohne die ursprüngliche Demo-Datenbank zu verändern.
    """

    # 保存原数据库路径，测试结束后恢复。
    # Den ursprünglichen Datenbankpfad speichern und nach dem Test wiederherstellen.
    original_db = storage.DB_FILE

    with TemporaryDirectory() as directory:
        try:
            # 所有测试只使用临时数据库。
            # Alle Tests verwenden ausschließlich die temporäre Datenbank.
            storage.DB_FILE = Path(directory) / "validation_test.db"
            storage.init_database()

            # 定义一条合法记录，作为各测试用例的基础。
            # Einen gültigen Datensatz als Grundlage für die Testfälle definieren.
            valid = {
                "attempt_id": str(uuid4()),
                "package_id": "P001",
                "started_at": "2026-12-06T10:00:00+00:00",
                "confirmed_at": "2026-12-06T10:00:10+00:00",
                "recommended_action": "HAND_TO_RECIPIENT",
                "actual_status": "DELIVERED",
                "failure_reason": None,
            }

            # 每个测试只修改需要检查的字段。
            # Jeder Test verändert nur die jeweils zu prüfenden Felder.
            invalid_cases = [
                (
                    "Leere Paketnummer",
                    {"package_id": ""},
                ),
                (
                    "Ungültiges Zeitformat",
                    {"started_at": "kein-zeitstempel"},
                ),
                (
                    "Fehlende Zeitzone",
                    {"started_at": "2026-12-06T10:00:00"},
                ),
                (
                    "Bestätigung vor Beginn",
                    {"confirmed_at": "2026-12-06T09:59:00+00:00"},
                ),
                (
                    "Nichtzustellung ohne Grund",
                    {
                        "actual_status": "NOT_DELIVERED",
                        "failure_reason": None,
                    },
                ),
                (
                    "Erfolgreiche Zustellung mit Fehlergrund",
                    {"failure_reason": "Unpassender Fehlergrund"},
                ),
                (
                    "Ergebnis passt nicht zur Empfehlung",
                    {"actual_status": "DELIVERED_TO_SAFE_PLACE"},
                ),
                (
                    "Prüfaktion als Zustellergebnis",
                    {"recommended_action": "CHECK_DATA"},
                ),
            ]

            # 无效记录必须在保存前被拒绝。
            # Ungültige Datensätze müssen vor dem Speichern abgewiesen werden.
            for name, changes in invalid_cases:
                attempt = {
                    **valid,
                    **changes,
                    "attempt_id": str(uuid4()),
                }

                try:
                    storage.save_attempt(**attempt)
                except ValueError as error:
                    print(f"PASS: {name} -> {error}")
                else:
                    raise AssertionError(
                        f"FAIL: Ungültiger Datensatz akzeptiert: {name}"
                    )

            # 被拒绝的记录不应写入数据库；查询后立即关闭连接。
            # Abgewiesene Datensätze dürfen nicht gespeichert werden;
            # die Verbindung nach der Abfrage sofort schließen.
            with closing(
                sqlite3.connect(storage.DB_FILE)
            ) as connection:
                count = connection.execute(
                    "SELECT COUNT(*) FROM delivery_attempts"
                ).fetchone()[0]

            if count != 0:
                raise AssertionError(
                    "FAIL: Ungültige Datensätze gespeichert."
                )

            # 检查合法记录仍然可以正常保存。
            # Prüfen, ob ein gültiger Datensatz weiterhin gespeichert wird.
            if not storage.save_attempt(**valid):
                raise AssertionError(
                    "FAIL: Gültiger Datensatz nicht eingefügt."
                )

            # 确认数据库中恰好只有一条合法记录。
            # Prüfen, ob die Datenbank genau einen gültigen Datensatz enthält.
            with closing(
                sqlite3.connect(storage.DB_FILE)
            ) as connection:
                count = connection.execute(
                    "SELECT COUNT(*) FROM delivery_attempts"
                ).fetchone()[0]

            if count != 1:
                raise AssertionError(
                    "FAIL: Unerwartete Datensatzanzahl."
                )

            print(
                f"\nPASS: {len(invalid_cases)} ungültige Fälle abgewiesen; "
                "1 gültiger Fall gespeichert."
            )

        finally:
            # 即使测试报错，也恢复原数据库路径。
            # Den ursprünglichen Datenbankpfad auch bei Testfehlern wiederherstellen.
            storage.DB_FILE = original_db

    print("Die Demo-Datenbank wurde nicht verändert.")


# 直接运行此文件时启动测试。
# Den Test starten, wenn diese Datei direkt ausgeführt wird.
if __name__ == "__main__":
    main()