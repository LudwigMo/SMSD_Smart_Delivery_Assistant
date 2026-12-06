import sqlite3

from storage import DB_FILE, save_attempt


def main():
    """
    重复保存已有记录，验证唯一编号去重。
    Prüft die Deduplizierung durch erneutes Speichern eines Datensatzes.
    """

    if not DB_FILE.exists():
        print("Keine Datenbank gefunden.")
        return

    # 读取一条已有记录及当前总数。
    # Einen vorhandenen Datensatz und die aktuelle Anzahl lesen.
    database_uri = DB_FILE.resolve().as_uri() + "?mode=ro"

    with sqlite3.connect(database_uri, uri=True) as connection:
        connection.row_factory = sqlite3.Row

        attempt = connection.execute(
            """
            SELECT *
            FROM delivery_attempts
            ORDER BY confirmed_at DESC
            LIMIT 1
            """
        ).fetchone()

        before = connection.execute(
            "SELECT COUNT(*) FROM delivery_attempts"
        ).fetchone()[0]

    if attempt is None:
        print("Keine Zustellversuche vorhanden.")
        return

    # 保持原编号和内容不变，再次调用保存函数。
    # Mit derselben ID und denselben Daten erneut speichern.
    inserted = save_attempt(
        attempt_id=attempt["attempt_id"],
        package_id=attempt["package_id"],
        started_at=attempt["started_at"],
        confirmed_at=attempt["confirmed_at"],
        recommended_action=attempt["recommended_action"],
        actual_status=attempt["actual_status"],
        failure_reason=attempt["failure_reason"],
    )

    with sqlite3.connect(database_uri, uri=True) as connection:
        after = connection.execute(
            "SELECT COUNT(*) FROM delivery_attempts"
        ).fetchone()[0]

    print(f"\nDatensätze vorher: {before}")
    print(f"Datensätze nachher: {after}")
    print(f"Neuer Datensatz eingefügt: {inserted}")

    # 重复写入应被忽略，记录总数应保持不变。
    # Der doppelte Eintrag muss ignoriert werden; die Anzahl bleibt gleich.
    if not inserted and before == after:
        print("PASS: Doppelter Zustellversuch wurde verhindert.")
    else:
        raise AssertionError("FAIL: Deduplizierung fehlgeschlagen.")


if __name__ == "__main__":
    main()