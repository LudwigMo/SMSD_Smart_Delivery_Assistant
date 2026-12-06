# Daten, Entscheidungslogik und Evaluation
# 数据、决策逻辑与评估

Verantwortlich: Zhenning Yu  
负责人：Zhenning Yu

## 1. Zielsetzung / 目标

Der Smart Delivery Assistant soll Zusteller dabei unterstützen,
relevante Paketinformationen abzurufen und situationsabhängige
Handlungsempfehlungen zu erhalten. Der entwickelte Teil des Prototyps
umfasst Paketdaten, Entscheidungsregeln, die Speicherung bestätigter
Zustellversuche und deren Auswertung.  
Smart Delivery Assistant 旨在帮助投递员获取相关包裹信息，并根据现场情况提供操作建议。
本部分原型包括包裹数据、决策规则、已确认投递尝试的保存与统计分析。

Eine zentrale Anforderung ist die Trennung zwischen Empfehlung und
tatsächlichem Ergebnis. Eine vorgeschlagene Ablage darf nicht automatisch
als erfolgreiche Zustellung gespeichert werden. Erst nach manueller
Bestätigung wird ein Ergebnis dokumentiert.  
核心要求是区分建议和实际结果。系统建议放置包裹，不代表投递已经成功；
只有人工确认后才记录实际结果。

Der Prototyp verwendet ein DHL-Zustellszenario als Anwendungsbeispiel.
Es werden ausschließlich fiktive Daten verwendet; eine Anbindung an
DHL-Systeme besteht nicht.  
原型以 DHL 投递场景为应用示例，全部采用虚构数据，不连接 DHL 系统。

## 2. Datenbasis und Datenfluss / 数据基础与数据流

### 2.1 Paketstammdaten / 包裹基础数据

Die Paketstammdaten werden in `data/packages.csv` gespeichert.
Jeder Datensatz enthält Paketnummer, Empfängername, Adresse, Etage,
Zustellhinweis, Ablagegenehmigung und gegebenenfalls einen Ablageort.  
包裹基础数据保存在 `data/packages.csv`，包括编号、收件人、地址、楼层、
投递备注、放置授权以及可能存在的授权地点。

Die fünf Demo-Pakete bilden unterschiedliche Situationen ab:
persönliche Übergabe, genehmigte Ablage, fehlende Genehmigung,
nicht zugänglicher Ablageort und unvollständige Ablagedaten.  
5个演示包裹分别用于测试当面交付、授权放置、缺少授权、
地点不可进入和放置数据不完整等情况。

### 2.2 Situationsdaten / 现场情况数据

Die Anwesenheit des Empfängers und die Nutzbarkeit des Ablageortes
werden im Terminal manuell abgefragt. Diese Angaben simulieren
die Wahrnehmung und Eingabe durch den Zusteller.  
终端通过人工问答获取收件人是否在家、放置地点是否可用，
以模拟投递员对现场情况的观察与输入。

Der Prototyp erkennt diese Situationen nicht selbstständig.
Auch die Paketidentifikation erfolgt im bisher geprüften Ablauf
durch Eingabe der Paketnummer.  
原型不会自主识别这些情况；目前已验证的流程通过输入包裹编号识别包裹。

### 2.3 Datenfluss / 数据流

Nach der Paketidentifikation werden die Stammdaten geladen.
Das Regelmodul kombiniert diese Daten mit den Situationsangaben
und erzeugt eine Empfehlung. Nach der manuellen Bestätigung
wird das tatsächliche Ergebnis in SQLite gespeichert.
Anschließend können die Datensätze exportiert und ausgewertet werden.  
识别包裹后，程序加载基础数据。规则模块结合基础数据与现场输入生成建议；
人工确认后，将实际结果保存至 SQLite，随后可以导出和分析记录。

Die derzeitige Verarbeitung erfolgt lokal.
MQTT und ThingsBoard sind Gegenstand der weiteren Integration.  
当前数据处理在本地完成，MQTT 与 ThingsBoard 属于后续对接内容。

## 3. Entscheidungslogik / 决策逻辑

Die Handlungsempfehlungen werden durch explizite Regeln erzeugt.
Diese Vorgehensweise ermöglicht eine nachvollziehbare Zuordnung
zwischen Eingaben und Empfehlungen. Es wird kein trainiertes
KI-Modell eingesetzt.  
操作建议通过明确规则生成，使输入与建议之间的关系可以解释和检查，
目前不使用训练得到的人工智能模型。

| Situation / 情况 | Empfehlung / 建议 |
|---|---|
| Paket unbekannt / 未知包裹 | CHECK_PACKAGE |
| Erforderliche Paketdaten fehlen / 缺少必要包裹数据 | CHECK_DATA |
| Empfänger zu Hause / 收件人在家 | HAND_TO_RECIPIENT |
| Empfänger abwesend, keine Ablagegenehmigung / 收件人不在且无放置授权 | REDELIVERY |
| Genehmigung vorhanden, Ablageort fehlt / 有授权但地点缺失 | CHECK_DATA |
| Nutzbarkeit noch nicht geprüft / 尚未检查地点是否可用 | CHECK_LOCATION |
| Genehmigter Ablageort nicht nutzbar / 授权地点不可用 | REDELIVERY |
| Genehmigter Ablageort nutzbar / 授权地点可用 | PLACE_AT_AUTHORIZED_LOCATION |

Die Ablagegenehmigung wird erst relevant, wenn der Empfänger
nicht zu Hause ist. Vor einer Ablageempfehlung müssen sowohl
eine Genehmigung als auch ein benannter, nutzbarer Ablageort vorliegen.  
只有收件人不在家时才需要判断放置授权。系统建议放置前，
必须同时具备授权、明确地点和地点可用这三个条件。

`REDELIVERY` beschreibt im Prototyp eine Empfehlung für das weitere
Vorgehen. Eine tatsächliche erneute Zustellung wird nicht automatisch
beauftragt.  
`REDELIVERY` 在原型中仅代表后续处理建议，不会自动安排真实的再次投递。

## 4. Speicherung und Datenqualität / 存储与数据质量

### 4.1 Speicherung von Zustellversuchen / 投递尝试存储

Die SQLite-Tabelle `delivery_attempts` speichert einzelne,
manuell bestätigte Zustellversuche. Ein Datensatz enthält eine
Versuch-ID, die Paketnummer, Beginn und Bestätigungszeit,
die Empfehlung, das tatsächliche Ergebnis und gegebenenfalls
einen Grund für die Nichtzustellung.  
SQLite 数据表 `delivery_attempts` 保存人工确认的单次投递尝试，
包括尝试编号、包裹编号、开始与确认时间、建议、实际结果，以及可能存在的未送达原因。

Für jeden neuen Versuch erzeugt die Anwendung eine UUID.
Die Versuch-ID dient als Primärschlüssel. Eine erneute Speicherung
derselben ID wird ignoriert, ohne die vorhandene Zeile zu überschreiben.
Ein neuer Versuch für dasselbe Paket kann dagegen eine neue ID erhalten.  
应用为每次新尝试生成 UUID，并以尝试编号作为主键。
重复保存相同编号不会新增或覆盖记录；
同一包裹的新一次投递尝试则可以使用新的编号。

Die Datenbank dokumentiert Versuche.
Ein separater endgültiger Paketstatus wird derzeit nicht verwaltet.  
数据库记录的是投递尝试，目前不单独维护包裹最终状态。

### 4.2 Validierung / 数据校验

Vor dem Schreiben prüft `validate_attempt()` die Pflichtfelder,
das Zeitformat, vorhandene Zeitzonen und die zeitliche Reihenfolge.
Zusätzlich werden die Kombination aus Empfehlung und Ergebnis
sowie die Angabe eines Fehlergrundes geprüft.  
写入前，`validate_attempt()` 检查必填字段、时间格式、时区和时间先后顺序，
并检查建议与实际结果的组合以及失败原因。

Bei Nichtzustellung ist ein nicht leerer Grund erforderlich.
Bei erfolgreicher Zustellung muss der Fehlergrund `None` sein.
Ungültige Datensätze werden durch `ValueError` abgewiesen.  
未送达时必须提供非空原因；成功投递时失败原因为 `None`。
无效记录通过 `ValueError` 被拒绝。

Die Prüfung ersetzt keine Kontrolle der realen Zustellsituation.
Sie prüft außerdem weder das UUID-Format noch die Existenz
der Paketnummer in der CSV-Datei. Diese Anforderungen müssen
vom aufrufenden Ablauf berücksichtigt werden.  
校验不能替代对真实现场情况的确认，也不会检查 UUID 格式或包裹编号是否存在于 CSV 中，
这些要求需要由调用流程保证。

### 4.3 Technische Umsetzung / 技术实现

SQL-Anweisungen verwenden Parameterplatzhalter.
Die Versuchsdaten werden dadurch getrennt vom SQL-Befehl übergeben.
Datenbankverbindungen werden nach der Verwendung geschlossen;
Schreibtransaktionen werden bei Erfolg bestätigt und bei Fehlern
zurückgerollt.  
SQL 语句使用参数占位符，使数据与 SQL 指令分开传入。
数据库连接使用后关闭，写入事务成功时提交，出错时回滚。

## 5. Kennzahlen und Feature Engineering / 指标与特征工程

### 5.1 Kennzahlen / 统计指标

Die Auswertung berücksichtigt die Anzahl gespeicherter Versuche,
die Verteilung der Ergebnisse, die Erfolgsquote und die mittlere
Bearbeitungsdauer.  
统计内容包括已保存尝试数、结果分布、成功率和平均操作处理时长。

Als erfolgreich gelten `DELIVERED` und `DELIVERED_TO_SAFE_PLACE`.
Die Erfolgsquote ist ihr Anteil an den abgeschlossenen Versuchen
mit den drei vorgesehenen Ergebniswerten.  
`DELIVERED` 和 `DELIVERED_TO_SAFE_PLACE` 被视为成功，
成功率为这两类结果占三种规定结果所构成的已完成尝试的比例。

Die Bearbeitungsdauer ergibt sich aus der Differenz zwischen
Bestätigungszeit und Startzeit. Ungültige Zeitangaben werden
bei der Dauerberechnung nicht berücksichtigt und separat gezählt.  
操作处理时长为确认时间与开始时间之差，
无效时间记录不参与时长计算，并单独计数。

### 5.2 Abgeleitete Merkmale / 衍生特征

Für die Demonstration der Datenaufbereitung werden unter anderem
Startstunde und Wochentag in UTC, Bearbeitungsdauer und ein
Indikator für Nichtzustellung erzeugt. Ergänzend werden die Dauer
des vorherigen Versuchs und ein gleitender Mittelwert über bis zu
drei Versuche gebildet.  
为演示数据预处理，程序生成 UTC 开始小时、星期、操作时长和未送达标记，
并生成前一次尝试的时长，以及最多3次尝试的移动平均值。

Die Reihenfolge richtet sich nach der Bestätigungszeit.
Vorheriger Versuch und gleitender Mittelwert beziehen sich auf
die gesamte Versuchsfolge, nicht auf einzelne Pakete.
Der gleitende Mittelwert enthält den aktuellen Versuch.  
记录按确认时间排序。前一次尝试和移动平均值针对全部尝试序列，
而非同一包裹；移动平均值包含当前尝试。

Aktuelle Bearbeitungsdauer und tatsächliches Ergebnis stehen
erst nach Abschluss zur Verfügung. Sie dürfen deshalb nicht
als vorab verfügbare Eingaben einer Zustellprognose behandelt werden.
Ein Vorhersagemodell wurde nicht trainiert.  
当前操作时长和实际结果只有完成后才能获得，
因此不能将其当作投递前已知的预测输入。目前没有训练预测模型。

## 6. Evaluation / 评估

### 6.1 Funktionale Prüfung / 功能检查

Die manuellen Szenarien prüften persönliche Übergabe,
genehmigte Ablage, fehlende Genehmigung, einen nicht zugänglichen
Ablageort, fehlende Ablagedaten und eine unbekannte Paketnummer.  
人工场景测试涵盖当面交付、授权放置、缺少授权、地点不可进入、
放置数据缺失和未知包裹编号。

Der Test zur wiederholten Speicherung zeigte bei vier vorhandenen
Datensätzen keine Veränderung der Anzahl. `save_attempt()` gab
für dieselbe Versuch-ID `False` zurück.  
重复保存测试中，原有4条记录的总数保持不变；
相同尝试编号再次保存时，`save_attempt()` 返回 `False`。

Der Validierungstest wies acht ungültige Fälle ab und speicherte
anschließend einen gültigen Datensatz. Die Prüfung erfolgte
in einer temporären Datenbank, ohne die Demo-Datenbank zu verändern.  
校验测试拒绝了8种无效情况，并成功保存1条合法记录。
测试在临时数据库中完成，没有修改演示数据库。

### 6.2 Ergebnisse der vier Demo-Versuche / 4次演示结果

| Kennzahl / 指标 | Ergebnis / 结果 |
|---|---|
| Gespeicherte Versuche / 已保存尝试 | 4 |
| Persönlich übergeben / 当面交付 | 1 |
| Genehmigt abgelegt / 授权放置 | 1 |
| Nicht zugestellt / 未送达 | 2 |
| Erfolgsquote / 成功率 | 50,0 % |
| Mittlere Bearbeitungsdauer / 平均操作处理时长 | 27,73 s |

![Ergebnisse der Demo-Versuche / 演示尝试结果](figures/demo_attempts.png)

Die Werte beschreiben ausschließlich die vier dokumentierten
Demo-Versuche. Die Bearbeitungsdauer enthält Eingaben und Pausen.
Sie misst daher die Bedienung des Prototyps und keine reale
Zustelldauer.  
上述数值仅描述已记录的4次演示尝试。操作时长包含输入和停顿，
因此反映的是原型操作过程，而非真实投递时长。

## 7. Grenzen und Weiterentwicklung / 局限与后续改进

Die geringe Anzahl gezielt ausgewählter Szenarien erlaubt keine
Aussage über die reale Zustellerfolgsquote, Zeitersparnis oder
Wirtschaftlichkeit. Eine Verbesserung der Zustelleffizienz wurde
mit diesen Tests nicht nachgewiesen.  
少量经过选择的场景不能用于判断真实投递成功率、节约时间或经济性，
这些测试尚未证明真实投递效率得到改善。

Für eine spätere Nutzenbewertung wäre ein Vergleich mit einem
bisherigen Arbeitsablauf unter vergleichbaren Bedingungen notwendig.
Dabei sollten neben Bearbeitungszeit und Fehlern auch
Verständlichkeit und Bedienbarkeit untersucht werden.  
后续评估实际价值时，需要在可比较的条件下与原有工作流程进行对照，
除处理时长和错误外，还应评估信息是否易懂以及系统是否易用。

Vor der Integration von Benutzeroberfläche, MQTT und ThingsBoard
müssen Nachrichtenformat und Schreibzuständigkeit abgestimmt werden.
Die vorhandene Trennung zwischen Empfehlung, manueller Bestätigung
und Speicherung soll dabei erhalten bleiben.  
对接用户界面、MQTT 和 ThingsBoard 前，需要明确消息格式和写入职责，
并保持建议、人工确认与保存之间的区分。