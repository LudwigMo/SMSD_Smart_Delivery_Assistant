# Windows- und Cloud-Integrationstest – 10.12.2026

KI-Unterstützung: ChatGPT, Zusammenfassung anhand von Sihans Screenshots und Originalexport. Keine unabhängige Fernprüfung des Rechners.

| Prüfung | Beobachtung | Befund |
|---|---|---|
| Web/Browser | Oberfläche geladen, HTTP 200 | bestanden |
| P001 | persönlich zugestellt | bestanden |
| P002 | genehmigt abgelegt | bestanden |
| P003/P004 | nicht zugestellt, Grund EA in beiden Datensätzen | Ergebnis belegt; Gründe für Analyse besser differenzieren |
| P005 | Abschluss gesperrt, Ablageort fehlt | bestanden |
| unbekannte Nummer | Paket nicht gefunden | bestanden |
| MQTT lokal | aMQTT 0.12.2 auf 127.0.0.1:1883; vier broker_received | bestanden |
| Cloud | vier thingsboard_synced; acht Telemetriefelder sichtbar | bestanden |
| Neuer Versuch | lokale und Cloud-KPI von 4 auf 5, zusätzlicher Zeitreihenpunkt | bestanden |
| QR | frühere fünf Bilddekodierungen in lokalem Testlog; konkreter Windows-Bedienweg nicht aus Endbild ersichtlich | Windows separat bestätigen |
| Dashboard | Originalexport: fünf Value Cards, ein Line Chart | bestanden |
| Auto-Refresh ohne manuelles Nachladen | aus Standbildern nicht ableitbar | offen |
| DB-Neustart Windows / Import in zweiten Tenant | nicht eindeutig dokumentiert | offen |

| KPI | Vier Versuche | Fünf Versuche |
|---|---:|---:|
| Gesamtversuche | 4 | 5 |
| Erfolgreich | 2 | 3 |
| Nicht zugestellt | 2 | 2 |
| Erfolgsquote | 50 % | 60 % |
| Ø Bedienungsdauer | 47,92 s | 41,02 s |

Die fünf Versuche betreffen vier verschiedene fiktive Pakete (P001 zweimal); P005 und die ungültige Nummer zählen nicht als bestätigte Versuche. Kein Nutzertest, keine repräsentative Erfolgsquote und kein Effizienznachweis. Die vier ersten Punkte der Zeitreihe wurden zeitnah gemeinsam nachgesendet. Der PDF-Beleg wurde nur um eine leere zweite Seite gekürzt; der Inhalt der ersten Seite blieb unverändert. PNG aus dem vom Nutzer exportierten WebP verlustfrei als PNG gespeichert; kein künstlicher Screenshot.

Belege im lokalen Projektarchiv (nicht im öffentlichen Git-Repository): `evidence/thingsboard_dashboard.pdf`, `evidence/thingsboard_dashboard.png`, `evidence/local_after_fifth_attempt.png`, `evidence/thingsboard_bridge_ack.png`.

## Erneute automatisierte Prüfung im Git-Clone

Am 10.12.2026 wurde nach Übernahme der 22 Integrationsdateien in den lokalen Branch `sihan-ui-iot` `python -m unittest discover -s tests -v` ausgeführt. Ergebnis laut von Sihan bereitgestellter Konsolenausgabe: 11 von 11 Tests bestanden, Laufzeit 1,087 s (`OK`). Die HTTP-400-Antworten bei gesperrter Bestätigung und unbekannter Paketnummer sind erwartete Negativtests. Der MQTT-Logiktest verwendet keinen Netzwerkzugriff. Die reale Cloud-Übertragung wurde separat wie oben beschrieben geprüft. Dieser Test ersetzt weder die ausstehenden manuellen Bedienprüfungen noch den Reproduktionstest auf dem Rechner des Teampartners.

KI-Hinweis: ChatGPT unterstützte die redaktionelle Ergänzung anhand der bereitgestellten Testausgabe.
