# Datenstrategie und Designentscheidungen
# 数据策略与设计决策

## 1. Ziel der Datennutzung / 数据使用目标

Wir kombinieren Paketinformationen mit Angaben zur aktuellen
Zustellsituation, um eine nachvollziehbare Handlungsempfehlung
zu erzeugen. Bestätigte Ergebnisse werden gespeichert und
anschließend ausgewertet.

我们将包裹信息与当前投递情况结合，生成可以解释的操作建议。
人工确认后的结果被保存，并用于后续分析。

Der datenbasierte Mehrwert liegt in der situationsabhängigen
Verknüpfung der Informationen: Derselbe Ablauf führt je nach
Anwesenheit und Ablagegenehmigung zu unterschiedlichen Empfehlungen.

数据价值体现在根据情景关联信息：
同一套流程会根据收件人是否在家、是否具有放置授权，
给出不同建议。

## 2. Datenquellen / 数据来源

| Quelle / 来源 | Inhalt / 内容 | Verwendung / 用途 |
|---|---|---|
| Fiktive CSV-Daten / 虚构CSV数据 | Paketnummer, Adresse, Hinweise, Ablagegenehmigung / 编号、地址、备注和授权 | Paketabfrage und Empfehlung / 查询与建议 |
| Manuelle Eingaben / 人工输入 | Anwesenheit und Zugänglichkeit / 是否在家、地点是否可用 | Aktuelle Situation erfassen / 描述现场情况 |
| Bestätigung / 人工确认 | Tatsächliches Ergebnis und Fehlergrund / 实际结果及失败原因 | Zustellversuch dokumentieren / 记录投递尝试 |
| Programm / 程序生成 | UUID und Zeitstempel / 唯一编号和时间戳 | Zuordnung, Deduplizierung und Zeitmessung / 关联、去重与计时 |

Es besteht keine Anbindung an interne DHL-Systeme.
Der Prototyp verwendet keine realen Empfängeradressen.

原型不接入DHL内部系统，不使用真实收件人地址。

## 3. Datenfluss / 数据流程

Aktuell implementiert:

当前已实现：

CSV → Paketabfrage → Regelprüfung → Empfehlung
→ manuelle Bestätigung → SQLite → CSV-Export → Analyse

Die MQTT-Übertragung und das ThingsBoard-Dashboard sind
separate Integrationsaufgaben und werden erst nach erfolgreicher
Umsetzung als implementiert dokumentiert.

MQTT传输和ThingsBoard看板属于单独的集成任务，
只有实际完成后才记录为已实现。

## 4. Designentscheidungen / 设计决策

### CSV für Paketstammdaten / CSV保存包裹基础信息

CSV ist einfach lesbar und kann ohne zusätzliche Infrastruktur
bearbeitet werden. Für fünf Demo-Pakete ist dieses Format ausreichend.

CSV便于阅读和编辑，无需额外基础设施，
足以保存五个演示包裹。

Bei größeren Datenmengen oder mehreren gleichzeitigen Nutzern
wäre eine zentrale Datenverwaltung erforderlich.

如果数据规模扩大或多个用户同时使用，
则需要集中管理包裹信息。

### SQLite für Zustellversuche / SQLite保存投递尝试

SQLite ermöglicht dauerhafte, strukturierte Speicherung
ohne einen separaten Datenbankserver.

SQLite能够持久、结构化地保存记录，
不需要单独配置数据库服务器。

Die aktuelle Tabelle speichert einzelne Versuche.
Sie verwaltet noch keinen separaten endgültigen Paketstatus.

当前表记录单次投递尝试，
尚未单独维护包裹的最终状态。

### Empfehlung und Ergebnis trennen / 分开记录建议和结果

Eine Empfehlung beschreibt die vorgeschlagene Handlung.
Der tatsächliche Abschluss muss gesondert bestätigt werden.

建议表示系统提出的操作，
实际是否完成必须单独确认。

Dadurch wird eine vorhandene Ablagegenehmigung nicht
automatisch als erfolgreiche Zustellung gewertet.

这样可以避免把“存在放置授权”自动当作“投递成功”。

### Eindeutige Versuch-ID / 唯一尝试编号

Jeder neue Versuch erhält eine UUID.
Erneutes Speichern derselben ID erzeugt keine zusätzliche Zeile.

每次新尝试生成一个UUID，
再次保存同一个编号不会新增记录。

Diese Deduplizierung betrifft die Versuch-ID.
Sie verhindert nicht mehrere unterschiedliche Versuche
für dasselbe Paket.

去重针对尝试编号，
不会阻止同一包裹产生多次不同尝试。

### Zeitstempel mit Zeitzone / 带时区的时间戳

Start und Bestätigung werden als ISO-Zeitstempel in UTC gespeichert.
Dadurch sind die Zeitangaben eindeutig vergleichbar.

开始和确认时间使用UTC时区的ISO格式保存，
便于明确比较时间。

Die gemessene Dauer umfasst den manuellen Bedienungsablauf,
nicht nur die technische Antwortzeit.

测得时长包含人工操作流程，
并非纯技术响应时间。

## 5. Datenqualität / 数据质量

Die Regelprüfung erkennt unter anderem unbekannte Pakete
und fehlende Ablageorte bei vorhandener Genehmigung.

规则检查能够识别未知包裹，
以及“有授权但没有放置地点”等异常。

Bei Export und Merkmalsberechnung werden Zeitangaben
und ausgewählte Werte geprüft.

导出和特征计算时检查时间信息及部分字段值。

Die Speicherfunktion prüft derzeit nicht sämtliche fachlichen
Bedingungen. Eine zentrale Validierung vor jedem Schreibzugriff
ist eine noch offene Verbesserung.

当前存储函数尚未检查全部业务条件。
在每次写入前进行集中校验，仍是待完善项。

## 6. Zugriff und Reproduzierbarkeit / 访问与复现

Quellcode, fiktive Paketdaten und Dokumentation werden
über GitHub gemeinsam verwaltet.

代码、虚构包裹数据和文档通过GitHub协作管理。

Die lokale Datenbank und automatisch erzeugte CSV-Dateien
sind durch .gitignore ausgeschlossen.

本地数据库和自动生成的CSV文件通过.gitignore排除。

Das ist eine Versionsverwaltungsentscheidung und ersetzt
keine Zugriffskontrolle oder Sicherheitsarchitektur.

这是版本管理安排，不能替代访问控制或安全架构。

Andere Teammitglieder können eigene Demo-Versuche ausführen
und die Auswertung mit den bereitgestellten Skripten reproduzieren.

其他组员可以自行执行模拟投递，
并使用提供的脚本复现分析流程。