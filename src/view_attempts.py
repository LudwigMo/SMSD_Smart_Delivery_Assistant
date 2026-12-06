import sqlite3

from storage import DB_FILE


def main():
    """
    以只读方式查看已保存的投递尝试。
    Zeigt gespeicherte Zustellversuche im schreibgeschützten Modus an.
    """

    if not DB_FILE.exists():
        print("Keine Datenbank gefunden. Zuerst eine Zustellung erfassen.")
        return

    # 只读连接，避免查询时意外创建或修改数据库。
    # Schreibgeschützte Verbindung verhindert das Anlegen oder Ändern der Datenbank.
    database_uri = DB_FILE.resolve().as_uri() + "?mode=ro"

    with sqlite3.connect(database_uri, uri=True) as connection:
        connection.row_factory = sqlite3.Row

        # 按确认时间读取记录，最新的记录显示在前面。
        # Datensätze nach Bestätigungszeit lesen, neueste zuerst.
        attempts = connection.execute(
            """
            SELECT *
            FROM delivery_attempts
            ORDER BY confirmed_at DESC
            """
        ).fetchall()

    print(f"\nGespeicherte Zustellversuche: {len(attempts)}")

    for attempt in attempts:
        print("\n" + "-" * 50)
        print(f"Versuch-ID: {attempt['attempt_id']}")
        print(f"Paket: {attempt['package_id']}")
        print(f"Beginn (UTC): {attempt['started_at']}")
        print(f"Bestätigt (UTC): {attempt['confirmed_at']}")
        print(f"Empfohlene Aktion: {attempt['recommended_action']}")
        print(f"Tatsächliches Ergebnis: {attempt['actual_status']}")

        if attempt["failure_reason"]:
            print(f"Fehlergrund: {attempt['failure_reason']}")


if __name__ == "__main__":
    main()