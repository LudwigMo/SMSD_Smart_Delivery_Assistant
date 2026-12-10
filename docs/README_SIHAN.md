# Sihan Liu – Integration und Demo / 集成与演示

**Stand: 10.12.2026 nach dem Windows-Integrationstest.** KI-Unterstützung: ChatGPT für Integrationscode, Tests und Dokumentation; Ausführung und Prüfung anhand der von Sihan bereitgestellten Screenshots. Die finale Abnahme und Dokumentation durch das Team bleiben erforderlich.

## 1. Installation (Windows PowerShell)

Im Projektordner (der Ordner mit `src`, `data` und `config`) starten. Für einen frischen Clone:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-sihan.txt
```

Für jeden neuen Terminal im Projektordner zuerst die passende Python-Datei bestimmen. Funktioniert sowohl mit `.venv` im Projektordner als auch im Elternordner (Sihans bisheriger Aufbau):

```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { '..\.venv\Scripts\python.exe' }
```

Bei bestehender Umgebung ist keine Neuinstallation nötig. `amqtt==0.12.2` wurde auf Sihans Windows-Rechner installiert; Python 3.13 (laut cp313-Paketen im Installationslog). Keine Docker-Installation nötig. Mosquitto/Compose bleiben als optionale Alternative; nicht beide Broker gleichzeitig auf Port 1883 starten.

## 2. Drei Terminals / 三个终端

Je Terminal im Projektordner die `$py`-Zeile aus Abschnitt 1 ausführen.

**Terminal A – Web:**

```powershell
& $py src/sihan_web.py
```

Browser: http://127.0.0.1:8501 . Lokal ohne MQTT nutzbar. Die Datenbank `data/delivery.db` bleibt erhalten. Sie wird nicht durch dieses Integrationspaket ersetzt. Vor einem Backup alle schreibenden Prozesse beenden; keine DB löschen, wenn Testdaten erhalten bleiben sollen.

**Terminal B – Broker:**

```powershell
$broker = Join-Path (Split-Path $py) 'amqtt.exe'
& $broker -c .\config\amqtt.yaml
```

Nur `127.0.0.1:1883`, anonyme Anmeldung ausschließlich für lokale Lehrdemo. Falls der bisherige Broker läuft, diesen weiterverwenden oder vor Neustart beenden. `Test-NetConnection 127.0.0.1 -Port 1883` aus einem anderen Terminal prüft TCP, nicht MQTT.

**Terminal C – Bridge:**

```powershell
$env:TB_HOST = 'mqtt.eu.thingsboard.cloud'
$env:TB_PORT = '8883'
$env:TB_TLS = '1'
$secret = Read-Host 'Access Token' -AsSecureString
$env:TB_TOKEN = [System.Net.NetworkCredential]::new('', $secret).Password
& $py src/iot_bridge.py
```

Den eigenen Device-Access-Token lokal eingeben, nicht in Dateien, Git oder Screenshots speichern. Bei `Not authorized` vollständigen aktuellen Token und Zugangstyp prüfen. TLS nicht abschalten. Nach Beenden mit Ctrl+C: `Remove-Item Env:TB_TOKEN -ErrorAction SilentlyContinue; Remove-Variable secret -ErrorAction SilentlyContinue`. Für reines lokales MQTT vor dem Start `TB_HOST` und `TB_TOKEN` aus der Umgebung entfernen. Nur eine Bridge-Instanz pro DB.

## 3. Demo und Datenfluss

| Paket | Eingaben | Erwartete Ausgabe |
|---|---|---|
| P001 | Empfänger Ja | Persönlich zugestellt |
| P002 | Empfänger Nein, Ort Ja | Genehmigt abgelegt |
| P003 | Empfänger Nein, keine Genehmigung | Nicht zugestellt, Grund angeben |
| P004 | Empfänger Nein, Ort Nein | Nicht zugestellt, Grund angeben |
| P005 | Empfänger Nein, Ablageort fehlt | Abschluss gesperrt |
| P999 | Unbekannte Nummer | Fehlermeldung |

QR-Bild z.B. `data/qr/P001.png` auswählen, QR-Code lesen. Situation wählen, Empfehlung ermitteln, tatsächliches Ergebnis bestätigen. UI aktualisiert den lokalen Sync-Status per „Übersicht aktualisieren“. Fiktive Pakete; keine echte DHL-Anbindung oder Datenbrille.

UI → SQLite → Python-Publisher → aMQTT → Python-Subscriber → ThingsBoard über TLS. Lokales Topic `smsd/delivery/attempts/v1`, QoS 1, retain false; Cloud-Topic `v1/devices/me/telemetry`, QoS 1. Die UI schreibt Zustellversuche, der Subscriber prüft die Nachricht gegen die lokale Originalaufzeichnung und schreibt den Sync-Status. `event_id` = `attempt_id`; die DB dient als dauerhafte Warteschlange. Cloud erhält absolute KPI-Snapshots und keine Namen, Adressen oder Freitextgründe. MQTT-PUBACK ist kein Exactly-once-Nachweis. Wiederholte Cloud-Telemetrie nach einem Absturz möglich. Zeitachse der Cloud entspricht hier Empfangs-/Synchronisationszeit, nicht ursprünglicher Zustellzeit.

## 4. Dashboard importieren

In ThingsBoard Cloud Europe (https://eu.thingsboard.cloud/) eigenes Device `SMSD Delivery Assistant` erstellen. Dashboard-Import über Dashboards und Import-Funktion: `config/thingsboard_dashboard.json` auswählen. Die Datei enthält die sechs Original-Widgets und Sihans ursprüngliche Device-ID, aber keine gefundenen Zugangsdaten. Bei anderem Device/Tenant alle sechs Datasources im Edit mode auf das eigene Device umstellen; Apply und Save. Import in einem anderen Tenant wurde nicht getestet. Keine historischen Telemetriedaten im JSON enthalten. Für ein unabhängiges neues Demo-Dataset neues Cloud-Device verwenden; bereits synchronisierte DB-Zeilen werden nicht automatisch an ein anderes Device neu gesendet.

| Widget | Key | Einheit |
|---|---|---|
| Gesamtversuche | attempt_count | – |
| Erfolgreich | successful_count | – |
| Nicht zugestellt | failed_count | – |
| Ø Bearbeitungsdauer | mean_duration_s | s |
| Erfolgsquote | success_rate | % |
| Bearbeitungsdauer im Zeitverlauf | last_duration_s | s |

Zusätzliche Telemetrie: `last_event_id`, `last_result`. Line chart: realtime, 2 h, aggregation NONE; am 14.12.2026 neue Demo-Ereignisse erzeugen oder historische Zeitspanne wählen. Chart-Mittelwert bezieht sich auf das Zeitfenster; KPI-Mittelwert auf alle lokalen Versuche.

## 5. Prüfungen und Grenzen

`& $py -m unittest discover -s tests -v` nutzt temporäre DB. Siehe `docs/test_sihan_log.txt` für die früheren 11 lokalen Tests und `docs/test_sihan_windows.md` für die späteren Windows-/Cloud-Ergebnisse. Im lokalen Git-Clone bestanden am 10.12.2026 erneut alle 11 Tests (1,087 s). Keine reale Effizienzstudie. QR-Bedienweg beim fünften Versuch, automatisches Update ohne manuelles Refresh und DB-Neustart auf Windows noch ausdrücklich bestätigen. Sichere Cloud-Verbindung, Wiederübermittlung von vier Datensätzen sowie fünfter neuer Versuch durch Screenshots belegt.

## 6. Git-Integration

Siehe `docs/GIT_SIHAN.md`. Diese Dateien ergänzen Zhenning's ursprüngliches Repository, ersetzen keine seiner Dateien. Das Haupt-README fasst den Integrationsstand zusammen; diese Anleitung enthält die detaillierte Einrichtung. Keine DB, .venv, Token oder persönliche lokale Einstellungen committen.

Quellen: https://thingsboard.io/docs/reference/mqtt-api/telemetry/ ; https://eclipse.dev/paho/files/paho.mqtt.python/html/ ; https://amqtt.readthedocs.io/ .
