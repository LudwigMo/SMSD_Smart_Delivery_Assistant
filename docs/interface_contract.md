# Schnittstellenbeschreibung / 接口说明

## 1. Aufgabenverteilung / 分工

- Zhenning Yu：包裹数据、投递规则、SQLite存储、导出与统计。
- Zhenning Yu: Paketdaten, Zustellregeln, SQLite-Speicherung, Export und Auswertung.
- Sihan Liu：用户界面、二维码识别、MQTT通信、ThingsBoard看板。
- Sihan Liu: Benutzeroberfläche, QR-Code-Erkennung, MQTT und ThingsBoard.

## 2. Paketdaten / 包裹数据

文件 / Datei: `data/packages.csv`

| Feld / 字段 | Bedeutung / 含义 |
|---|---|
| package_id | Paketnummer / 包裹编号 |
| recipient_name | Empfängername / 收件人姓名 |
| address | Adresse / 地址 |
| floor | Etage / 楼层 |
| delivery_note | Zustellhinweis / 投递备注 |
| dropoff_authorized | Zeichenkette "true" oder "false" / 字符串 |
| dropoff_location | Genehmigter Ablageort / 授权放置地点 |

CSV中的授权字段保持为字符串。
Das Genehmigungsfeld aus der CSV bleibt eine Zeichenkette.

## 3. Empfehlung / 建议接口

Modul / 模块: `src/delivery_rules.py`

```python
get_delivery_recommendation(
    package,
    recipient_home,
    dropoff_accessible=None,
)
```

输入 / Eingaben:

- `package`: 包裹字典；未找到时为None。
  Paket-Dictionary; bei unbekannter Nummer None.
- `recipient_home`: Python布尔值True或False。
  Python-Bool True oder False.
- `dropoff_accessible`: True、False或尚未检查时的None。
  True, False oder None, falls noch nicht geprüft.

返回 / Rückgabe:

```python
{
    "action": "PLACE_AT_AUTHORIZED_LOCATION",
    "message": "..."
}
```

| action | 界面处理 / Verhalten der Oberfläche |
|---|---|
| CHECK_PACKAGE | 提示核对编号 / Paketnummer prüfen |
| CHECK_DATA | 提示核查数据，不允许完成 / Daten prüfen; Abschluss sperren |
| HAND_TO_RECIPIENT | 显示当面交付建议 / Persönliche Übergabe empfehlen |
| CHECK_LOCATION | 询问地点是否可用，再次调用规则 / Zugänglichkeit abfragen und Regeln erneut aufrufen |
| PLACE_AT_AUTHORIZED_LOCATION | 显示放置建议 / Genehmigte Ablage empfehlen |
| REDELIVERY | 显示未送达后的处理建议 / Weiteres Vorgehen bei Nichtzustellung anzeigen |

建议本身不改变数据库。
Eine Empfehlung allein verändert die Datenbank nicht.

## 4. Speicherung / 保存接口

Modul / 模块: `src/storage.py`

程序启动时调用一次：
Beim Programmstart einmal aufrufen:

```python
init_database()
```

人工确认后保存：
Nach manueller Bestätigung speichern:

```python
saved = save_attempt(
    attempt_id=attempt_id,
    package_id=package_id,
    started_at=started_at,
    confirmed_at=confirmed_at,
    recommended_action=action,
    actual_status=actual_status,
    failure_reason=failure_reason,
)
```

| 参数 / Parameter | 约定 / Vereinbarung |
|---|---|
| attempt_id | 每次尝试唯一的UUID字符串 / Eindeutige UUID pro Versuch |
| package_id | CSV中存在的编号 / Vorhandene Paketnummer |
| started_at | 开始时间，带时区的ISO格式 / Beginn als ISO-Zeit mit Zeitzone |
| confirmed_at | 确认时间，带时区的ISO格式 / Bestätigung als ISO-Zeit mit Zeitzone |
| recommended_action | 规则返回的action / action aus der Empfehlung |
| actual_status | 人工确认的实际结果 / Manuell bestätigtes Ergebnis |
| failure_reason | 未送达原因；成功时为None / Grund bei Nichtzustellung, sonst None |

合法结果 / Zulässige Ergebnisse:

- `DELIVERED`: 已当面交付 / Persönlich übergeben.
- `DELIVERED_TO_SAFE_PLACE`: 已授权放置 / Genehmigt abgelegt.
- `NOT_DELIVERED`: 未送达 / Nicht zugestellt.

返回True表示新增记录；False表示尝试编号已存在。
True bedeutet neu gespeichert; False bedeutet bereits vorhandene Versuch-ID.

## 5. Integration / 对接约定

1. 界面显示德语；代码注释和函数说明使用中德双语。
   Die Oberfläche ist deutsch; Kommentare und Docstrings sind zweisprachig.

2. 一次尝试开始时生成UUID和开始时间，界面刷新时保持不变。
   UUID und Startzeit beim Beginn erzeugen und bei UI-Neuläufen beibehalten.

3. 保存前必须人工确认实际结果。
   Das tatsächliche Ergebnis muss vor dem Speichern manuell bestätigt werden.

4. CHECK_PACKAGE和CHECK_DATA不保存为已完成投递。
   CHECK_PACKAGE und CHECK_DATA werden nicht als abgeschlossene Zustellung gespeichert.

5. 当前save_attempt只负责写入与按ID去重，尚不校验全部业务字段。
   save_attempt übernimmt derzeit Speicherung und ID-Deduplizierung,
   jedoch noch keine vollständige fachliche Validierung.

6. 当前数据库记录投递尝试，尚不维护包裹的最终状态表。
   Die Datenbank speichert Versuche; ein endgültiger Paketstatus wird noch nicht separat verwaltet.

7. MQTT消息格式和写入入口在接入前共同确定，避免界面与后台重复写入。
   MQTT-Nachrichtenformat und Schreibzuständigkeit vor der Integration abstimmen,
   damit Oberfläche und Backend nicht doppelt schreiben.

## 6. Bisher geprüft / 已检查内容

- 当面交付 / Persönliche Übergabe.
- 授权放置 / Genehmigte Ablage.
- 无授权，未送达 / Keine Genehmigung, nicht zugestellt.
- 放置地点不可用 / Ablageort nicht zugänglich.
- 授权地点缺失 / Fehlender Ablageort.
- 未知包裹编号 / Unbekannte Paketnummer.
- 同一尝试编号重复保存被忽略 / Doppelte Versuch-ID wird ignoriert.
- 程序重启后可读取记录 / Datensätze bleiben nach Programmende erhalten.
- CSV导出与基础统计 / CSV-Export und grundlegende Kennzahlen.

测试数据是演示数据，不能用于证明真实配送效率改善。
Die Demo-Daten belegen keine Verbesserung realer Zustelleffizienz.