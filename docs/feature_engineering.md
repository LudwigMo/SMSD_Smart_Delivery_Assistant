# Feature Engineering und erste Analyse
# 特征工程与初步分析

## 1. Datengrundlage / 数据基础

Die Analyse basiert auf vier manuell durchgeführten
Demo-Zustellversuchen. Die Ergebnisse werden in SQLite
gespeichert und durch analyze_attempts.py als CSV exportiert.

分析基于四次人工执行的模拟投递尝试。
结果保存在SQLite中，并通过analyze_attempts.py导出为CSV。

Die Paketstammdaten sind fiktiv. Die Zeitstempel entstehen
bei der tatsächlichen Bedienung des Prototyps.

包裹基础信息是虚构的；时间戳来自实际操作原型的过程。

## 2. Datenprüfung / 数据检查

Vor der Merkmalsberechnung prüfen wir:

计算特征之前，我们检查：

- Lesbare Zeitstempel mit Zeitzone.
  时间戳可以解析，并包含时区。
- Bestätigungszeit liegt nicht vor der Startzeit.
  确认时间不早于开始时间。
- Bearbeitungsdauer ist endlich und nicht negativ.
  操作时长为有限的非负数。
- Zustellstatus gehört zu den drei zulässigen Ergebnissen.
  投递状态属于三种合法结果之一。

Ungültige Datensätze werden bei der Merkmalsberechnung
übersprungen und gezählt. Die Originaldaten bleiben erhalten.

无效记录在特征计算时被跳过并计数，原始数据保持不变。

Bei der bisherigen Ausführung wurden vier Datensätze
verarbeitet und keine Datensätze übersprungen.

本次运行处理了四条记录，没有跳过任何记录。

## 3. Merkmale / 特征

| Merkmal / 特征 | Berechnung / 计算 | Zweck / 用途 |
|---|---|---|
| hour_utc | Stunde des Beginns in UTC / 开始时间的UTC小时 | Gruppierung nach Tageszeit / 按时段分组 |
| weekday_utc | Wochentag des Beginns; Montag = 0 / 开始日期的星期，周一为0 | Gruppierung nach Wochentag / 按星期分组 |
| failed_attempt | NOT_DELIVERED = 1, sonst 0 / 未送达为1，否则为0 | Berechnung von Fehleranteilen / 计算失败比例 |
| processing_duration_seconds | Bestätigung minus Beginn / 确认时间减开始时间 | Beschreibung der Bedienungsdauer / 描述操作时长 |
| previous_duration_seconds | Dauer des vorher abgeschlossenen Versuchs / 前一次已完成尝试的时长 | Lag-Merkmal / 滞后特征 |
| rolling_mean_3_seconds | Mittelwert der letzten höchstens drei Versuche einschließlich des aktuellen / 包含当前记录的最近最多三次平均时长 | Glättung kurzfristiger Schwankungen / 平滑短期波动 |

Die Datensätze werden nach Bestätigungszeit sortiert.
Der erste Versuch hat keinen vorherigen Wert; das Feld bleibt leer.

记录按确认时间排序。第一次尝试没有前一次时长，因此该字段为空。

Am Anfang umfasst das gleitende Fenster nur einen oder zwei
Versuche. Erst ab dem dritten Versuch enthält es drei Werte.

开始时滚动窗口只有一次或两次尝试，从第三次起才包含三个值。

Die Lag- und Rolling-Merkmale beziehen sich auf die Reihenfolge
aller abgeschlossenen Versuche, nicht auf dasselbe Paket.

滞后和滚动特征基于所有已完成尝试的顺序，
并不是只比较同一个包裹。

## 4. Erste Ergebnisse / 初步结果

Von vier abgeschlossenen Versuchen waren zwei erfolgreich:
eine persönliche Übergabe und eine genehmigte Ablage.
Zwei Versuche endeten ohne Zustellung.

四次已结束尝试中，两次成功，包括一次当面交付和一次授权放置；
另两次未送达。

Die Erfolgsquote beträgt damit 50,0 %.
Die mittlere Bearbeitungsdauer beträgt 27,73 Sekunden.

因此成功率为50.0%，平均操作时长为27.73秒。

Diese Werte beschreiben ausschließlich die ausgewählten
Demo-Versuche und sind keine repräsentative Zustellstatistik.

这些数值仅描述选定的模拟尝试，不是具有代表性的配送统计。

![Demo-Ergebnisse und Bearbeitungsdauer](figures/demo_attempts.png)

## 5. Zeitliche Interpretation / 时间分析解释

Die vier Beobachtungen zeigen unterschiedliche Bearbeitungszeiten.
Ein gleitender Mittelwert kann diese Schwankungen zusammenfassen,
belegt jedoch keinen langfristigen Trend.

四条记录显示操作时长不同。
滚动均值可以概括这些波动，但不能证明长期趋势。

Da die Versuche innerhalb eines kurzen Zeitraums durchgeführt
wurden, lassen sich tägliche oder wöchentliche Saisonalitäten
nicht sinnvoll untersuchen. Auch Stationarität lässt sich
mit dieser kleinen Stichprobe nicht belastbar beurteilen.

由于测试集中在很短的时间内，无法合理分析日周期或周周期；
样本过小，也无法可靠判断平稳性。

Längere Zeiten können durch Eingaben, Nachdenken oder Pausen
entstehen. Aus diesen Daten lässt sich ihre Ursache nicht
eindeutig bestimmen.

较长耗时可能来自输入、思考或停顿。
这些数据无法明确区分具体原因。

## 6. Beschreibung und Vorhersage / 描述与预测

Die aktuelle Analyse beschreibt bereits abgeschlossene Versuche.
Der gleitende Mittelwert enthält deshalb den aktuellen Wert.

当前分析描述已完成的尝试，因此滚动均值包含当前记录。

Für eine Vorhersage vor der Zustellung dürfen das aktuelle
Endergebnis und die aktuelle Gesamtdauer nicht als Eingaben
verwendet werden. Auch historische Merkmale dürfen nur Daten
enthalten, die zum Vorhersagezeitpunkt bereits verfügbar waren.

如果以后进行投递前预测，不能把当前最终结果或完整操作时长
作为输入；历史特征也只能使用预测时点之前已知的数据。

Im aktuellen Prototyp werden diese Merkmale noch nicht
für ein trainiertes Vorhersagemodell eingesetzt.

当前原型尚未使用这些特征训练预测模型。

## 7. Reproduktion / 复现

Im Projektverzeichnis ausführen:

在项目根目录运行：

    python src/analyze_attempts.py
    python src/build_features.py
    python src/plot_attempts.py

Erzeugte Dateien:

生成文件：

- data/attempts_export.csv
- data/attempt_features.csv
- docs/figures/demo_attempts.png

Die CSV-Dateien werden lokal neu erzeugt und nicht mit Git versioniert.
Auf einem neuen Rechner sind zunächst Demo-Versuche durchzuführen.

CSV在本地重新生成，不纳入Git版本管理。
在新电脑上需要先运行模拟投递以产生记录。