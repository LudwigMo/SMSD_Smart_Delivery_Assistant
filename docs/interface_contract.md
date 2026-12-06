# Schnittstellenbeschreibung / 接口说明

## 1. Aufgabenverteilung / 分工

- **Zhenning Yu**: Paketdaten, Zustellregeln, SQLite-Speicherung, Export, Auswertung und Feature Engineering.  
  **Zhenning Yu**：包裹数据、投递规则、SQLite 存储、导出、统计与特征工程。

- **Sihan Liu**: Benutzeroberfläche, QR-Code-Erkennung, MQTT-Kommunikation und ThingsBoard-Dashboard.  
  **Sihan Liu**：用户界面、二维码识别、MQTT 通信与 ThingsBoard 看板。

Die Aufgabenverteilung beschreibt nicht den Fertigstellungsstand. MQTT und ThingsBoard sind für die weitere Integration vorgesehen.  
分工不代表所有功能已经完成；MQTT 与 ThingsBoard 属于后续对接内容。

## 2. Paketdaten / 包裹数据

Datei / 文件: `data/packages.csv`

| Feld / 字段 | Bedeutung / 含义 |
|---|---|
| package_id | Paketnummer / 包裹编号 |
| recipient_name | Empfängername / 收件人姓名 |
| address | Adresse / 地址 |
| floor | Etage / 楼层 |
| delivery_note | Zustellhinweis / 投递备注 |
| dropoff_authorized | Zeichenkette `"true"` oder `"false"` / 字符串 `"true"` 或 `"false"` |
| dropoff_location | Genehmigter Ablageort / 授权放置地点 |

Das Genehmigungsfeld bleibt nach dem CSV-Import eine Zeichenkette und wird im Regelmodul ausgewertet.  
从 CSV 读取的授权字段保持为字符串，由规则模块判断。

Alle Paket- und Empfängerdaten sind fiktive Demo-Daten. Es besteht keine Verbindung zu DHL-Systemen.  
所有包裹和收件人信息均为虚构演示数据，不连接 DHL 系统。

## 3. Empfehlungsschnittstelle / 建议接口

Modul / 模块: `src/delivery_rules.py`

```python
get_delivery_recommendation(
    package,
    recipient_home,
    dropoff_accessible=None,
)
```

### Eingaben / 输入

- `package`: Paket-Dictionary; bei unbekannter Paketnummer `None`.  
  包裹字典；未找到包裹编号时为 `None`。

- `recipient_home`: Python-Bool `True` oder `False`.  
  Python 布尔值 `True` 或 `False`。

- `dropoff_accessible`: `True` bei nutzbarem Ablageort, `False` bei nicht nutzbarem Ablageort und `None`, solange keine Prüfung erfolgt ist.  
  地点可用时为 `True`，不可用时为 `False`，尚未检查时为 `None`。

### Rückgabe / 返回

```python
{
    "action": "PLACE_AT_AUTHORIZED_LOCATION",
    "message": "..."
}
```

`action` dient der Programmsteuerung; `message` enthält einen deutschen Anzeigetext.  
`action` 用于程序处理，`message` 是供界面显示的德语说明。

| action | Verhalten der Oberfläche / 界面处理 |
|---|---|
| CHECK_PACKAGE | Paketnummer prüfen; Abschluss sperren / 提示核对包裹编号，不允许完成 |
| CHECK_DATA | Daten prüfen; Abschluss sperren / 提示核查数据，不允许完成 |
| HAND_TO_RECIPIENT | Persönliche Übergabe empfehlen und tatsächliches Ergebnis abfragen / 显示当面交付建议，并询问实际结果 |
| CHECK_LOCATION | Nutzbarkeit abfragen und Regeln erneut aufrufen / 询问地点是否可用，并再次调用规则 |
| PLACE_AT_AUTHORIZED_LOCATION | Genehmigte Ablage empfehlen und tatsächliches Ergebnis abfragen / 显示授权放置建议，并询问实际结果 |
| REDELIVERY | Weiteres Vorgehen bei Nichtzustellung anzeigen und Erfassung bestätigen lassen / 显示未送达后的处理建议，并确认是否记录未送达 |

Eine Empfehlung allein verändert die Datenbank nicht und bestätigt keine erfolgte Zustellung.  
建议本身不改变数据库，也不证明投递已经完成。

`REDELIVERY` bezeichnet eine Handlungsempfehlung im Demo-Ablauf und plant keine reale erneute Zustellung.  
`REDELIVERY` 仅表示演示流程中的后续处理建议，不会自动安排真实的再次投递。

## 4. Speicherungsschnittstelle / 保存接口

Modul / 模块: `src/storage.py`

### Initialisierung / 初始化

Beim Programmstart einmal aufrufen:  
程序启动时调用一次：

```python
init_database()
```

Die Funktion erstellt bei Bedarf das Datenverzeichnis und die Tabelle, ohne vorhandene Datensätze zu löschen.  
该函数在需要时创建数据目录和数据表，不清空已有记录。

### Speichern / 保存

Nach manueller Bestätigung des tatsächlichen Ergebnisses aufrufen:  
人工确认实际结果后调用：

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

| Parameter / 参数 | Vereinbarung / 调用约定 |
|---|---|
| attempt_id | Eindeutige UUID-Zeichenkette pro Versuch / 每次尝试唯一的 UUID 字符串 |
| package_id | Vom Aufrufer in der CSV gefundene Paketnummer / 调用方已从 CSV 中找到的包裹编号 |
| started_at | Beginn im ISO-Format mit Zeitzone; einheitlich UTC verwenden / 开始时间，带时区的 ISO 格式；统一使用 UTC |
| confirmed_at | Zeitpunkt der manuellen Bestätigung im ISO-Format mit Zeitzone; einheitlich UTC verwenden / 人工确认时间，带时区的 ISO 格式；统一使用 UTC |
| recommended_action | Empfehlung aus dem letzten Regelaufruf / 最后一次规则调用返回的建议动作 |
| actual_status | Manuell bestätigtes tatsächliches Ergebnis / 人工确认的实际结果 |
| failure_reason | Nicht leerer Grund bei Nichtzustellung; bei Erfolg `None` / 未送达时填写非空原因；成功时为 `None` |

### Zulässige Kombinationen / 允许保存的组合

| recommended_action | actual_status |
|---|---|
| HAND_TO_RECIPIENT | DELIVERED oder / 或 NOT_DELIVERED |
| PLACE_AT_AUTHORIZED_LOCATION | DELIVERED_TO_SAFE_PLACE oder / 或 NOT_DELIVERED |
| REDELIVERY | NOT_DELIVERED |

| actual_status | Bedeutung / 含义 |
|---|---|
| DELIVERED | Persönlich übergeben / 已当面交付 |
| DELIVERED_TO_SAFE_PLACE | Am genehmigten Ablageort abgelegt / 已在授权地点放置 |
| NOT_DELIVERED | Nicht zugestellt / 未送达 |

### Rückgabewerte und Fehler / 返回值与异常

- `True`: Ein neuer Datensatz wurde gespeichert.  
  新增记录成功。

- `False`: Die `attempt_id` ist bereits vorhanden; es wurde nichts eingefügt oder überschrieben.  
  该 `attempt_id` 已存在，没有新增或覆盖记录。

- `ValueError`: Die Validierung ist fehlgeschlagen; es wurde kein Datensatz geschrieben.  
  数据校验失败，没有写入记录。

Datenbankverbindungen werden nach der Operation geschlossen. Schreibtransaktionen werden bei Erfolg bestätigt und bei Fehlern zurückgerollt.  
数据库连接在操作结束后关闭；写入事务成功时提交，出错时回滚。

## 5. Datenvalidierung / 数据校验

`save_attempt()` ruft vor dem Schreiben `validate_attempt()` auf und prüft:  
`save_attempt()` 在写入前调用 `validate_attempt()`，检查以下内容：

- Pflichtfelder müssen nicht leere Zeichenketten sein.  
  必填字段必须是非空字符串。

- Beginn und Bestätigung müssen als lesbare ISO-Zeitangaben mit Zeitzone vorliegen.  
  开始时间和确认时间必须是可解析且包含时区的 ISO 时间。

- Die Bestätigung darf nicht vor dem Beginn liegen.  
  确认时间不能早于开始时间。

- Empfehlung und tatsächliches Ergebnis müssen den zulässigen Kombinationen aus Abschnitt 4 entsprechen.  
  建议动作与实际结果必须符合第4节的允许组合。

- Bei Nichtzustellung ist ein nicht leerer Grund erforderlich; bei Erfolg muss `failure_reason` den Wert `None` haben.  
  未送达必须提供非空原因；成功投递时 `failure_reason` 必须为 `None`。

### Umfang der Validierung / 校验范围

Die Speicherungsschicht prüft derzeit nicht:  
当前存储层不检查以下内容：

- Ob `attempt_id` dem UUID-Format entspricht.  
  `attempt_id` 是否符合 UUID 格式。

- Ob `package_id` in der CSV-Datei vorhanden ist.  
  `package_id` 是否存在于 CSV 中。

- Ob Zeitangaben einheitlich UTC verwenden; geprüft wird nur das Vorhandensein einer Zeitzone.  
  时间是否统一使用 UTC；当前仅要求包含时区。

- Ob Genehmigung und Situation vor Ort tatsächlich gültig sind.  
  授权信息与现场情况是否真实有效。

Die Oberfläche muss daher gefundene Paketdaten verwenden und die Situation sowie das tatsächliche Ergebnis vom Zusteller bestätigen lassen.  
因此，界面必须使用已查找到的包裹数据，并由投递员确认现场情况和实际结果。

## 6. Integrationsvereinbarungen / 对接约定

1. Die Oberfläche ist deutsch; Kommentare und Docstrings stehen zuerst auf Deutsch und anschließend auf Chinesisch.  
   界面显示德语；代码注释和函数说明先写德语，再写中文。

2. UUID und UTC-Startzeit werden beim Beginn eines Versuchs erzeugt und bei UI-Neuläufen beibehalten.  
   一次尝试开始时生成 UUID 和 UTC 开始时间，界面刷新时保持不变。

3. Vor dem Speichern ist das tatsächliche Ergebnis manuell zu bestätigen; eine angezeigte Empfehlung bedeutet keine abgeschlossene Zustellung.  
   保存前必须人工确认实际结果；显示建议不等于完成投递。

4. `CHECK_PACKAGE`, `CHECK_DATA` und `CHECK_LOCATION` werden nicht als bestätigte Zustellergebnisse gespeichert.  
   `CHECK_PACKAGE`、`CHECK_DATA` 和 `CHECK_LOCATION` 不作为已确认投递结果保存。

5. Die Oberfläche muss `ValueError` abfangen, den Validierungsfehler anzeigen und darf keine erfolgreiche Speicherung melden.  
   界面需要捕获 `ValueError`，显示校验失败原因，不显示保存成功。

6. Wiederholtes Speichern desselben Versuchs verwendet dieselbe UUID; ein tatsächlich neuer Versuch erhält eine neue UUID.  
   同一次尝试重复保存时继续使用相同 UUID；真正开始新的投递尝试时生成新 UUID。

7. Die Datenbank speichert Zustellversuche; ein endgültiger Paketstatus wird nicht separat verwaltet.  
   数据库目前记录投递尝试，不单独维护包裹最终状态表。

8. MQTT-Nachrichtenformat und eine eindeutige Schreibzuständigkeit werden vor der Integration abgestimmt, damit Oberfläche und Backend nicht doppelt schreiben.  
   MQTT 消息格式与唯一写入入口在接入前共同确定，避免界面和后台重复写入。

## 7. Bisherige Prüfungen / 已检查内容

### Ablauf und Speicherung / 流程与存储

- Persönliche Übergabe.  
  当面交付。

- Genehmigte Ablage.  
  授权放置。

- Nichtzustellung bei fehlender Ablagegenehmigung.  
  无授权时记录未送达。

- Nichtzustellung bei nicht zugänglichem Ablageort.  
  放置地点不可用时记录未送达。

- Datenprüfung bei fehlendem Ablageort; kein Abschluss wird gespeichert.  
  授权地点缺失时提示检查数据，不保存完成结果。

- Kein Abschluss bei unbekannter Paketnummer.  
  未知包裹编号不保存完成结果。

- Kein zusätzlicher Datensatz bei wiederholter Speicherung derselben Versuch-ID.  
  相同尝试编号重复保存时不新增记录。

- Datensätze bleiben nach einem Programmneustart lesbar.  
  程序重启后仍可读取记录。

- CSV-Export, grundlegende Kennzahlen und Erstellung der Demo-Diagramme.  
  CSV 导出、基础统计与演示图表生成。

### Validierungstest / 数据校验测试

Ausführen:  
运行：

```powershell
python src/check_validation.py
```

Folgende acht ungültige Fälle wurden erfolgreich abgewiesen:  
已验证以下8种无效情况被拒绝：

1. Leere Paketnummer / 包裹编号为空。
2. Ungültiges Zeitformat / 时间格式无效。
3. Fehlende Zeitzone / 时间缺少时区。
4. Bestätigung vor Beginn / 确认时间早于开始时间。
5. Nichtzustellung ohne Grund / 未送达但没有原因。
6. Erfolgreiche Zustellung mit Fehlergrund / 成功投递却包含失败原因。
7. Ergebnis passt nicht zur Empfehlung / 实际结果与建议不匹配。
8. Prüfaktion als Abschluss speichern / 将检查动作作为完成记录保存。

Zusätzlich wurde geprüft: Abgewiesene Datensätze wurden nicht geschrieben; ein gültiger Datensatz konnte gespeichert werden.  
同时验证：被拒绝的记录没有写入，1条合法记录可以保存。

Der Test verwendet eine temporäre Datenbank und verändert die Demo-Datenbank nicht.  
测试使用临时数据库，不修改演示数据库。

### Prüfung der wiederholten Speicherung / 重复保存检查

```powershell
python src/check_duplicate.py
```

Bei derselben Versuch-ID bleibt die Datensatzanzahl unverändert; `save_attempt()` gibt `False` zurück.  
使用相同尝试编号时，记录总数保持不变，`save_attempt()` 返回 `False`。

## 8. Interpretation und Grenzen / 结果解释与限制

Die Tests verwenden fiktive Pakete und manuell erzeugte Bedienungsdaten zur Prüfung der Prototypfunktionen.  
测试使用虚构包裹和人工操作记录，只用于验证原型功能。

Die Bearbeitungsdauer enthält Eingaben und Pausen und entspricht keiner realen Zustelldauer.  
处理时长包含输入和停顿，不等同于真实配送时长。

Die Demo-Erfolgsquote beschreibt ausschließlich die ausgewählten Testszenarien und belegt keine Verbesserung der realen Zustelleffizienz.  
演示成功率只描述所选测试场景，不能用于证明真实配送效率改善。