# Testprotokoll / 测试记录

## 1. Ziel / 目标

Die Tests prüfen die Zustellregeln, die Speicherung bestätigter Ergebnisse
und die grundlegende Datenqualität des Prototyps.  
测试用于检查原型的投递规则、已确认结果的保存和基础数据质量。

Verwendet werden ausschließlich fiktive Paketdaten und manuelle Demo-Abläufe.  
所有测试均使用虚构包裹数据和人工演示流程。

## 2. Funktionstests / 功能测试

| Fall / 场景 | Eingabe oder Situation / 输入或情况 | Erwartetes Verhalten / 预期行为 | Ergebnis / 结果 |
|---|---|---|---|
| P001 | Empfänger zu Hause; Übergabe bestätigt / 收件人在家，确认交付 | HAND_TO_RECIPIENT → DELIVERED | Bestanden / 通过 |
| P002 | Empfänger abwesend; genehmigte Garage nutzbar; Ablage bestätigt / 收件人不在，授权车库可用，确认放置 | PLACE_AT_AUTHORIZED_LOCATION → DELIVERED_TO_SAFE_PLACE | Bestanden / 通过 |
| P003 | Empfänger abwesend; keine Ablagegenehmigung / 收件人不在，无放置授权 | REDELIVERY → NOT_DELIVERED mit Grund / 附未送达原因 | Bestanden / 通过 |
| P004 | Empfänger abwesend; Gartenhaus nicht zugänglich / 收件人不在，花园小屋不可进入 | REDELIVERY → NOT_DELIVERED mit Grund / 附未送达原因 | Bestanden / 通过 |
| P005 | Empfänger abwesend; Genehmigung vorhanden, Ablageort fehlt / 收件人不在，有授权但地点缺失 | CHECK_DATA; kein bestätigtes Ergebnis speichern / 不保存已确认结果 | Bestanden / 通过 |
| Unbekannte Nummer / 未知编号 | Paketnummer nicht vorhanden / 包裹编号不存在 | CHECK_PACKAGE; kein bestätigtes Ergebnis speichern / 不保存已确认结果 | Bestanden / 通过 |

## 3. Wiederholte Speicherung / 重复保存

Ausführen / 运行:

`python src/check_duplicate.py`

Ein vorhandener Zustellversuch wird erneut mit derselben Versuch-ID gespeichert.  
使用相同尝试编号，再次保存一条已有投递记录。

Beobachtet / 实际观察:

- Datensätze vorher: 4 / 保存前记录数：4。
- Datensätze nachher: 4 / 保存后记录数：4。
- Rückgabewert: False / 返回值：False。

Ergebnis: Die wiederholte Speicherung derselben Versuch-ID erzeugt
keinen zusätzlichen Datensatz.  
结果：重复保存相同尝试编号不会新增记录。

## 4. Datenvalidierung / 数据校验

Ausführen / 运行:

`python src/check_validation.py`

| Ungültiger Fall / 无效情况 | Erwartung / 预期 | Ergebnis / 结果 |
|---|---|---|
| Leere Paketnummer / 空包裹编号 | ValueError | Bestanden / 通过 |
| Ungültiges Zeitformat / 无效时间格式 | ValueError | Bestanden / 通过 |
| Fehlende Zeitzone / 缺少时区 | ValueError | Bestanden / 通过 |
| Bestätigung vor Beginn / 确认时间早于开始时间 | ValueError | Bestanden / 通过 |
| Nichtzustellung ohne Grund / 未送达但无原因 | ValueError | Bestanden / 通过 |
| Erfolgreiche Zustellung mit Fehlergrund / 成功投递却有失败原因 | ValueError | Bestanden / 通过 |
| Ergebnis passt nicht zur Empfehlung / 结果与建议不匹配 | ValueError | Bestanden / 通过 |
| Prüfaktion als Abschluss / 检查动作作为完成记录 | ValueError | Bestanden / 通过 |

Alle acht ungültigen Fälle wurden abgewiesen, ohne Datensätze zu speichern.
Ein gültiger Datensatz wurde anschließend erfolgreich gespeichert.  
8种无效情况均被拒绝，且没有写入记录；随后一条合法记录保存成功。

Die Prüfung verwendet eine temporäre Datenbank.
Die ursprüngliche Demo-Datenbank bleibt unverändert.  
测试使用临时数据库，原有演示数据库保持不变。

## 5. Auswertung der Demo-Daten / 演示数据统计

Stand: Auswertung der vier dokumentierten Demo-Versuche.  
统计范围：已记录的4次演示投递尝试。

| Kennzahl / 指标 | Wert / 数值 |
|---|---|
| Gespeicherte Versuche / 已保存尝试 | 4 |
| Persönlich übergeben / 当面交付 | 1 |
| Genehmigt abgelegt / 授权放置 | 1 |
| Nicht zugestellt / 未送达 | 2 |
| Erfolgsquote abgeschlossener Versuche / 已完成尝试的成功率 | 50,0 % |
| Mittlere Bearbeitungsdauer / 平均操作处理时长 | 27,73 s |
| Ungültige Zeitangaben / 无效时间记录 | 0 |

Die Erfolgsquote wird als Anteil erfolgreicher Ergebnisse
(DELIVERED und DELIVERED_TO_SAFE_PLACE) an allen abgeschlossenen Versuchen berechnet.  
成功率为成功结果（DELIVERED 和 DELIVERED_TO_SAFE_PLACE）
占全部已完成尝试的比例。

Die Bearbeitungsdauer entspricht der Differenz zwischen
Bestätigungszeit und Startzeit und enthält Eingaben sowie Pausen.  
操作处理时长为确认时间与开始时间之差，包含输入和停顿。

![Ergebnisse der Demo-Versuche / 演示尝试结果](figures/demo_attempts.png)

## 6. Export und Merkmalsbildung / 导出与特征生成

Folgende Schritte wurden erfolgreich ausgeführt:  
以下步骤已成功运行：

- CSV-Export mit `analyze_attempts.py`.  
  使用 `analyze_attempts.py` 导出 CSV。
- Diagrammerstellung mit `plot_attempts.py`.  
  使用 `plot_attempts.py` 生成图表。
- Merkmalsbildung mit `build_features.py`: vier Zeilen, keine übersprungenen Datensätze.  
  使用 `build_features.py` 生成特征：4行，没有跳过的记录。

## 7. Grenzen / 局限

Die Tests belegen das Verhalten in den aufgeführten Szenarien,
jedoch keine vollständige Fehlerfreiheit.  
测试证明了上述场景中的程序行为，不能证明程序完全没有错误。

Die vier Demo-Versuche sind keine repräsentative Stichprobe
für reale Paketlieferungen.  
4次演示尝试不是真实包裹配送的代表性样本。

Aus Erfolgsquote und Bearbeitungsdauer lässt sich keine Verbesserung
der realen Zustelleffizienz ableiten.  
不能根据这些成功率和操作时长推断真实配送效率有所改善。

Benutzeroberfläche, QR-Code-Erkennung, MQTT und ThingsBoard
sind durch dieses Testprotokoll noch nicht als integriert geprüft.  
本测试记录尚未验证用户界面、二维码识别、MQTT 和 ThingsBoard 的集成。