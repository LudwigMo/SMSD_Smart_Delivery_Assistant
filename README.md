# Smart Delivery Assistant

Ein intelligenter Assistenzdienst für die Paketzustellung.  
面向包裹投递的智能辅助服务。

Studienprojekt im Modul SMSD an der HSBI.  
HSBI 的 SMSD 课程项目。

## 1. Projektidee / 项目构想

Der Smart Delivery Assistant unterstützt Zusteller bei der Anzeige
von Paketinformationen und bei situationsabhängigen Entscheidungen.  
Smart Delivery Assistant 帮助投递员查看包裹信息，并根据现场情况提供操作建议。

Die Idee einer Datenbrille wird im Prototyp durch eine einfache
Benutzeroberfläche simuliert. Der bisher geprüfte Ablauf läuft im Terminal.  
原型计划通过简单用户界面模拟智能眼镜，目前已验证的流程在终端运行。

Das DHL-Szenario dient als Anwendungsbeispiel.
Es besteht keine Verbindung zu DHL-Systemen. Alle Paketdaten sind fiktiv.  
DHL 场景仅作为应用示例，不连接 DHL 系统，所有包裹数据均为虚构数据。

## 2. Funktionsumfang / 功能范围

Bereits umgesetzt und geprüft:  
已经实现并检查：

- Paketnummer eingeben und Paketinformationen anzeigen.  
  输入包裹编号，显示包裹信息。
- Handlungsempfehlung anhand der Zustellsituation erzeugen.  
  根据投递情况生成操作建议。
- Tatsächliches Ergebnis manuell bestätigen.  
  人工确认实际投递结果。
- Bestätigte Zustellversuche in SQLite speichern.  
  将已确认的投递尝试保存至 SQLite。
- Ungültige Datensätze vor dem Speichern abweisen.  
  在保存前拒绝无效记录。
- Wiederholte Speicherung derselben Versuch-ID verhindern.  
  防止相同尝试编号重复保存。
- Datensätze anzeigen, als CSV exportieren und auswerten.  
  查看记录、导出 CSV 并进行统计。
- Demo-Diagramme und Merkmale erzeugen.  
  生成演示图表和特征。

Für die weitere Integration vorgesehen:  
后续计划对接：

- Benutzeroberfläche zur Simulation einer Datenbrille.  
  模拟智能眼镜的用户界面。
- QR-Code-Erkennung.  
  二维码识别。
- MQTT-Kommunikation und ThingsBoard-Dashboard.  
  MQTT 通信与 ThingsBoard 看板。

## 3. Aufgabenverteilung / 分工

| Mitglied / 成员 | Aufgaben / 任务 |
|---|---|
| Zhenning Yu | Paketdaten, Zustellregeln, SQLite, Validierung, Export, Auswertung und Feature Engineering / 包裹数据、投递规则、SQLite、校验、导出、统计与特征工程 |
| Sihan Liu | Benutzeroberfläche, QR-Code-Erkennung, MQTT und ThingsBoard / 用户界面、二维码识别、MQTT 与 ThingsBoard |

## 4. Einrichtung / 环境配置

Alle folgenden Befehle im Projektverzeichnis ausführen.  
以下命令均在项目根目录运行。

Abhängigkeiten installieren:  
安装依赖：

```powershell
python -m pip install -r requirements.txt
```

Die bisherige Entwicklung und Ausführung erfolgte mit Python 3.12.7.  
目前使用 Python 3.12.7 进行开发和运行。

SQLite ist Bestandteil der Python-Standardbibliothek.
Matplotlib wird für die Diagrammerstellung benötigt.  
SQLite 属于 Python 标准库，Matplotlib 用于生成图表。

## 5. Zustellablauf starten / 启动投递流程

```powershell
python src/main.py
```

Eine Paketnummer eingeben und die Fragen im Terminal beantworten.
Ja-/Nein-Fragen akzeptieren `j`, `ja`, `n` und `nein`.  
输入包裹编号并回答终端中的问题。
是非问题接受 `j`、`ja`、`n` 和 `nein`。

Die Empfehlung wird zuerst angezeigt.
Gespeichert wird erst nach Bestätigung des tatsächlichen Ergebnisses.  
程序先显示建议，只有确认实际结果后才保存记录。

Die Datenbank `data/delivery.db` wird beim Programmstart bei Bedarf erstellt.  
程序启动时会在需要时创建数据库 `data/delivery.db`。

### Demo-Szenarien / 演示场景

| Paket / 包裹 | Situation / 情况 | Erwartete Empfehlung / 预期建议 |
|---|---|---|
| P001 | Empfänger zu Hause / 收件人在家 | HAND_TO_RECIPIENT |
| P002 | Empfänger abwesend; Garage nutzbar / 收件人不在，车库可用 | PLACE_AT_AUTHORIZED_LOCATION |
| P003 | Empfänger abwesend; keine Genehmigung / 收件人不在，无放置授权 | REDELIVERY |
| P004 | Empfänger abwesend; Gartenhaus nicht zugänglich / 收件人不在，花园小屋不可进入 | REDELIVERY |
| P005 | Empfänger abwesend; genehmigter Ablageort fehlt / 收件人不在，授权地点缺失 | CHECK_DATA |
| P999 | Unbekannte Paketnummer / 未知包裹编号 | CHECK_PACKAGE |

`REDELIVERY` ist eine Empfehlung im Demo-Ablauf.
Eine reale erneute Zustellung wird nicht automatisch organisiert.  
`REDELIVERY` 是演示流程中的建议，不会自动安排真实的再次投递。

## 6. Gespeicherte Versuche anzeigen / 查看已保存记录

```powershell
python src/view_attempts.py
```

Die Datenbank speichert einzelne Zustellversuche.
Ein endgültiger Paketstatus wird nicht separat verwaltet.  
数据库记录每次投递尝试，不单独维护包裹最终状态。

## 7. Export, Auswertung und Diagramme / 导出、统计与图表

Zunächst Demo-Versuche über `main.py` speichern.
Danach die folgenden Befehle der Reihe nach ausführen:  
先通过 `main.py` 保存演示投递尝试，再依次运行以下命令：

```powershell
python src/analyze_attempts.py
python src/plot_attempts.py
python src/build_features.py
```

| Ausgabe / 输出 | Inhalt / 内容 |
|---|---|
| data/attempts_export.csv | Exportierte Versuche mit Bearbeitungsdauer / 包含操作时长的投递记录 |
| docs/figures/demo_attempts.png | Diagramme der Demo-Ergebnisse und Bearbeitungsdauer / 演示结果与操作时长图表 |
| data/attempt_features.csv | Abgeleitete Merkmale / 生成的特征 |

Bei zusätzlichen Demo-Versuchen ändern sich Kennzahlen und Diagramme.  
增加演示记录后，统计指标和图表也会变化。

## 8. Prüfungen / 检查

### Datenvalidierung / 数据校验

```powershell
python src/check_validation.py
```

Prüft acht ungültige Fälle und einen gültigen Datensatz
mit einer temporären Datenbank. Die Demo-Datenbank bleibt unverändert.  
使用临时数据库检查8种无效情况和1条合法记录，不修改演示数据库。

### Wiederholte Speicherung / 重复保存

```powershell
python src/check_duplicate.py
```

Benötigt mindestens einen vorhandenen Demo-Datensatz.
Prüft, ob dieselbe Versuch-ID ohne zusätzlichen Datensatz erneut verarbeitet wird.  
需要至少一条已有演示记录。
检查重复处理相同尝试编号时是否不会新增记录。

## 9. Dokumentation / 文档

- [Schnittstellenbeschreibung / 接口说明](docs/interface_contract.md)
- [Datenstrategie / 数据策略](docs/data_strategy.md)
- [Feature Engineering / 特征工程](docs/feature_engineering.md)
- [Testprotokoll / 测试记录](docs/test_results.md)

## 10. Zusammenarbeit / 协作

Änderungen werden auf persönlichen Arbeitsbranches entwickelt
und anschließend über einen Pull Request nach `main` integriert.  
在个人工作分支上开发修改，然后通过 Pull Request 合并至 `main`。

Der Analysebranch von Zhenning heißt `zhenning-analysis`.  
Zhenning 的分析工作分支为 `zhenning-analysis`。

Laufzeitdatenbanken, erzeugte CSV-Dateien und lokale Zugangsdaten
werden gemäß `.gitignore` nicht versioniert.
Nach dem Klonen werden eigene Demo-Datensätze lokal erzeugt.  
按照 `.gitignore`，运行数据库、生成的 CSV 和本地凭据不纳入版本控制。
克隆项目后，需要在本地生成自己的演示记录。

Kommentare und Docstrings stehen zuerst auf Deutsch,
anschließend auf Chinesisch. Die Benutzeroberfläche ist deutsch.  
注释和函数说明先写德语，再写中文；用户界面使用德语。

## 11. Grenzen / 局限

Die Daten stammen aus ausgewählten manuellen Demo-Szenarien.
Sie sind keine repräsentative Stichprobe realer Zustellungen.  
数据来自选定的人工演示场景，不是真实配送的代表性样本。

Die Bearbeitungsdauer enthält Eingaben und Pausen.
Sie entspricht keiner realen Zustelldauer.  
操作时长包含输入和停顿，不等同于真实投递时长。

Die Ergebnisse belegen keine Verbesserung der realen Zustelleffizienz.  
这些结果不能证明真实配送效率有所改善。

Die erzeugten Merkmale dienen der Demonstration.
Es wurde kein Vorhersagemodell trainiert.  
生成的特征用于演示，目前没有训练预测模型。