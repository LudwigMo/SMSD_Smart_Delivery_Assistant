import sqlite3
from contextlib import closing
from datetime import datetime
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

    # 退出时提交或回滚事务，然后关闭数据库连接。
    # Beim Verlassen die Transaktion bestätigen oder zurückrollen und die Verbindung schließen.
    with closing(sqlite3.connect(DB_FILE)) as connection, connection:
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


def validate_attempt(
    attempt_id,
    package_id,
    started_at,
    confirmed_at,
    recommended_action,
    actual_status,
    failure_reason,
):
    """
    检查投递记录的必填字段、时间和结果一致性。
    Prüft Pflichtfelder, Zeiten und Konsistenz des Zustellergebnisses.
    """

    # 必填字段必须是非空字符串。
    # Pflichtfelder müssen nicht leere Zeichenketten sein.
    required_fields = {
        "attempt_id": attempt_id,
        "package_id": package_id,
        "started_at": started_at,
        "confirmed_at": confirmed_at,
        "recommended_action": recommended_action,
        "actual_status": actual_status,
    }

    for name, value in required_fields.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{name}: Nicht leere Zeichenkette erforderlich."
            )

    # 时间必须采用可解析的 ISO 格式。
    # Zeitangaben müssen ein lesbares ISO-Format verwenden.
    try:
        start = datetime.fromisoformat(started_at)
        end = datetime.fromisoformat(confirmed_at)
    except ValueError as error:
        raise ValueError("Ungültiges ISO-Zeitformat.") from error

    # 时间必须包含时区，且确认时间不能早于开始时间。
    # Zeiten müssen eine Zeitzone enthalten; die Bestätigung darf nicht vor dem Beginn liegen.
    if start.utcoffset() is None or end.utcoffset() is None:
        raise ValueError(
            "Zeitangaben müssen eine Zeitzone enthalten."
        )

    if end < start:
        raise ValueError(
            "Bestätigung darf nicht vor dem Beginn liegen."
        )

    # 定义当前原型允许保存的建议与实际结果组合。
    # Zulässige Kombinationen aus Empfehlung und Ergebnis für den Prototyp festlegen.
    allowed_results = {
        "HAND_TO_RECIPIENT": {
            "DELIVERED",
            "NOT_DELIVERED",
        },
        "PLACE_AT_AUTHORIZED_LOCATION": {
            "DELIVERED_TO_SAFE_PLACE",
            "NOT_DELIVERED",
        },
        "REDELIVERY": {
            "NOT_DELIVERED",
        },
    }

    if recommended_action not in allowed_results:
        raise ValueError(
            "Diese Empfehlung darf nicht als Abschluss gespeichert werden."
        )

    if actual_status not in allowed_results[recommended_action]:
        raise ValueError(
            "Ergebnis passt nicht zur empfohlenen Aktion."
        )

    # 未送达必须说明原因；成功记录不应包含失败原因。
    # Nichtzustellung benötigt einen Grund; Erfolg darf keinen Fehlergrund haben.
    if actual_status == "NOT_DELIVERED":
        if not isinstance(failure_reason, str) or not failure_reason.strip():
            raise ValueError(
                "Bei Nichtzustellung ist ein Grund erforderlich."
            )
    elif failure_reason is not None:
        raise ValueError(
            "Bei erfolgreicher Zustellung muss failure_reason None sein."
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
    返回 True 表示新增成功，False 表示该编号已存在。
    Speichert jeden Zustellversuch anhand seiner ID nur einmal.
    True bedeutet neu gespeichert, False bedeutet bereits vorhanden.
    """

    # 写入之前校验数据，失败时抛出 ValueError。
    # Daten vor dem Schreiben prüfen; bei Fehlern ValueError auslösen.
    validate_attempt(
        attempt_id=attempt_id,
        package_id=package_id,
        started_at=started_at,
        confirmed_at=confirmed_at,
        recommended_action=recommended_action,
        actual_status=actual_status,
        failure_reason=failure_reason,
    )

    # 退出时提交或回滚事务，然后关闭数据库连接。
    # Beim Verlassen die Transaktion bestätigen oder zurückrollen und die Verbindung schließen.
    with closing(sqlite3.connect(DB_FILE)) as connection, connection:

        # 使用参数占位符传入数据，避免拼接 SQL。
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