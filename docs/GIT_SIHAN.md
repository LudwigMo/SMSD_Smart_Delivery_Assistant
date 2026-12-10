# Git-Integration / 合并到 GitHub

Dieses Paket enthält ausschließlich Sihans Ergänzungen gegenüber dem bereitgestellten ursprünglichen Repository (Commit 4ad9f4cbb67329d8774272382be5147f85b76042). Die fachlichen Originaldateien bleiben unverändert; das Haupt-README wird separat um den Integrationsstand ergänzt. Gegen einen neueren Online-Stand wurde kein Vergleich durchgeführt. Kein Push erfolgt.

1. Aus dem aktuellen Team-Repository einen frischen Clone erstellen (GitHub: Code → HTTPS → URL kopieren). Nicht im ZIP-Ordner `git init` ausführen.
2. In den Clone wechseln; `git status`, `git switch main`, `git pull --ff-only`, `git switch -c sihan-ui-iot` ausführen (falls Branch bereits existiert, bewusst vorhandenen Branch nutzen). Vor dem Kopieren prüfen, ob Sihan-Dateien bereits existieren; Konflikte mit Team klären.
3. Inhalt des Integrationspakets in den Clone kopieren (Ordner config, data/qr, docs, src, tests und die beiden Root-Dateien). Dateien im bestehenden Arbeitsordner sind ggf. neuer als diese Version: vor Überschreiben sichern und vergleichen.
4. Haupt-README ergänzen: `[Sihan – UI, MQTT und ThingsBoard](docs/README_SIHAN.md)` und den aktuellen Integrationsstand aus `docs/test_sihan_windows.md` nennen. Einen ggf. vorhandenen alten Abschnitt 12 aktualisieren, nicht doppelt anhängen.
5. Installation und Tests nach README_SIHAN. `git status --short`, `git diff`, dann gezielt die gewünschten neuen Dateien stagen. Niemals Token, `.venv`, `data/delivery.db`, DB-Nebenfiles oder unkontrollierte Screenshots stagen. Im bestehenden .gitignore sind Laufzeitdaten bereits ausgeschlossen. Originalbelege verbleiben zunächst im lokalen Projektarchiv; nur nach Teamfreigabe und Prüfung veröffentlichen. Keine echten Kundendaten.
6. `git diff --cached --stat` und `git diff --cached` prüfen. Commit z. B. `Add web UI, MQTT bridge and ThingsBoard dashboard`. `git push -u origin sihan-ui-iot`. Pull Request nach main, Partner prüft und führt Integrationstest durch.

Die exportierte Dashboard-Datei enthält die ursprüngliche Device-ID (keinen erkannten Token); bei anderem Account Device neu binden. Die Cloud-Daten selbst sind nicht Teil des Git-Repositories.
