import sqlite3
from pathlib import Path


# 确定项目根目录和数据库路径。
# Projektverzeichnis und Datenbankpfad bestimmen.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "data" / "delivery.db"


def init_database():
    """
    创建用于保存已确认投递尝试的数据表。
    Erstellt die Tabelle für bestätigte Zustellversuche.
    """

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_FILE) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS delivery_attempts (
                attempt_id TEXT PRIMARY KEY,
                package_id TEXT NOT NULL,
                started_at TEXT NOT NULL,
                confirmed_at TEXT NOT NULL,
                recommended_action TEXT NOT NULL,
                actual_status TEXT NOT NULL,
                failure_reason TEXT
            )
            """
        )


def save_attempt(
    attempt_id,
    package_id,
    started_at,
    confirmed_at,
    recommended_action,
    actual_status,
    failure_reason=None,
):
    """
    保存投递尝试，同一尝试编号只记录一次。
    Speichert jeden Zustellversuch anhand seiner ID nur einmal.
    """

    with sqlite3.connect(DB_FILE) as connection:
        # 使用参数占位符传入数据，避免拼接SQL。
        # Daten über Platzhalter übergeben, statt SQL zusammenzusetzen.
        cursor = connection.execute(
            """
            INSERT INTO delivery_attempts (
                attempt_id,
                package_id,
                started_at,
                confirmed_at,
                recommended_action,
                actual_status,
                failure_reason
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(attempt_id) DO NOTHING
            """,
            (
                attempt_id,
                package_id,
                started_at,
                confirmed_at,
                recommended_action,
                actual_status,
                failure_reason,
            ),
        )

        # 返回是否新增了一条记录。
        # Gibt an, ob ein neuer Datensatz eingefügt wurde.
        return cursor.rowcount == 1