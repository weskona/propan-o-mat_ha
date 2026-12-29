# Changelog

Alle nennenswerten Änderungen an der Home-Assistant-Integration PROPAN-O-MAT stehen in dieser Datei.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionierung folgt
[Semantic Versioning](https://semver.org/lang/de/):

- **MAJOR** – Logdatei, Einstellungen oder Voraussetzungen ändern sich inkompatibel (z. B. neue Mindestversion von Home Assistant)
- **MINOR** – neue Funktionen, abwärtskompatibel
- **PATCH** – Fehlerbehebungen

Die Version steht in `custom_components/propan_o_mat/manifest.json`. Für eine neue Version den Inhalt von
`## [Unveröffentlicht]` in einen Abschnitt `## [X.Y.Z] - JJJJ-MM-TT` verschieben, die Links unten ergänzen und die Version im
Manifest hochzählen – der Workflow legt dann das Release mit diesem Abschnitt als Text an.

## [Unveröffentlicht]

## [1.1.6] - 2026-12-29

### Behoben
- Geräteliste in den Einstellungen brauchte auf manchen Systemen fast 3 s Rechenzeit in HA (bei nur wenigen
  ESPHome-Geräten). Jetzt nur noch über die Indizes von HA (Geräte je ESPHome-Eintrag, Sensoren „…_waage_rohwert“) statt
  über alle Geräte und deren Entitäten

## [1.1.5] - 2026-12-29

### Geändert
- Panel holt die Geräteliste erst nach der Auswertung – HA arbeitet die Anfragen nacheinander ab, eine langsame Liste hält
  die Anzeige so nicht mehr auf
- Ladezeiten schlüsseln die Rechenzeit der Geräteliste in HA in ihre Teilschritte auf

## [1.1.4] - 2026-12-29

### Geändert
- Panel holt die Liste der ESPHome-Geräte nur noch, wenn die Einstellungen offen sind (oder noch keine Waage gewählt ist) –
  beim Öffnen bleibt nur eine Anfrage für die Waagen
- Ladezeiten zeigen für Waagen und Geräteliste zusätzlich die Rechenzeit in HA; so lässt sich erkennen, ob HA oder die
  Verbindung bremst

## [1.1.3] - 2026-12-29

### Geändert
- **Keine automatische Suche nach Waagen mehr:** Die Waagen trägt man im Panel unter Einstellungen ein – Eingabefeld mit
  Vorschlagsliste aller ESPHome-Geräte (filtert beim Tippen, Geräte mit PROPAN-O-MAT-Firmware zuerst), Entfernen per ✕.
  Beim ersten Start übernimmt die Integration einmalig die bisher gefundenen Waagen, danach gilt nur die Auswahl

### Behoben
- Panel lud bei vielen Entitäten in HA lange (mehrere Sekunden, HA dabei blockiert): Die automatische Suche ging bei jedem
  Öffnen alle Entitäten durch und bereitete dabei für jede die Namensliste neu auf. Entfällt jetzt; die Zuordnung der
  Entitäten einer gewählten Waage ist zudem über 200-mal schneller

## [1.1.2] - 2026-12-29

### Geändert
- Panel öffnet schneller: zeigt sofort den zuletzt geladenen Stand (im Browser gespeichert) und holt die frischen Daten im
  Hintergrund; HA liefert eine unveränderte Auswertung aus dem Zwischenspeicher, statt das Protokoll neu zu lesen
- Reiter Einstellungen zeigt die Ladezeiten (erste Anzeige, Waagen, Auswertung, davon Zeit in HA) für die Fehlersuche
- Einschwingkorrektur: Hinweis, warum es noch keinen Vorschlag gibt, passt jetzt zur Lage (alte Firmware, USB-Betrieb ohne
  Schlaf, noch zu wenige Wachphasen) statt immer „braucht die neue Firmware“

## [1.1.1] - 2026-12-29

### Behoben
- Panel erkennt, wenn nach einem Update noch die alte Integration läuft (HA nicht neu gestartet), und sagt das, statt
  „Keine Waage gefunden“ zu zeigen; die Geräteliste zeigt ihren Fehler
- Panel-Datei wird vom Browser zwischengespeichert (versionierte Adresse), lädt also nicht bei jedem Öffnen neu
- Hinweis „Keine Waage gefunden“ nennt nicht mehr die lokale `gasflaschenwaage.yaml`

## [1.1.0] - 2026-12-29

### Hinzugefügt
- ESPHome-Firmware der Waage unter `esphome/` (mit Schriften und Symbolen) und Gerätevorlagen je Display-Variante in
  `esphome/vorlagen/`, die sie als Remote Package aus diesem Repository laden – Update per „Install“ im ESPHome-Dashboard
- Korrekturen in die Waage übernehmen: Kalibrierung (Nullpunkt, Faktor), Einschwingkorrektur und Temperaturausgleich aus der
  Auswertung per Knopf in die Firmware schreiben; schläft die Waage, beim nächsten Aufwachen. Ereignis „Korrektur“ im Protokoll
- Auswertung: Einschwingkurve über die Zeit seit dem Wecken (neuer Firmware-Sensor „Zeit seit Wecken“) mit angepasster
  Exponentialkurve (Größe, Zeitkonstante); Vorschlag für Temperaturkoeffizient und Bezugstemperatur
- Firmware: Einstellungen Einschwingkorrektur, Einschwingzeitkonstante, Temperaturkoeffizient, Bezugstemperatur; die Temperatur
  des im Panel gewählten Sensors schreibt die Integration beim Aufwachen in „Temperatur Aufstellort“ (ohne neue bis 3 h die letzte); Diagnose „Zeit seit Wecken“, „Korrektur“,
  „Temperatur Ausgleich“; Webseite der Waage (`http://<IP>/`) zur Bedienung ohne Home Assistant
- Panel: Reiter **Einstellungen** (Zahnrad) mit Auswahl der Waagen – automatisch alle Geräte mit „Waage Rohwert“, oder von Hand
  beliebige ESPHome-Geräte dazunehmen bzw. ausblenden; der Temperatursensor ist von Protokoll dorthin umgezogen

### Geändert
- Firmware: Sensoren „Akku“ und „Akku Spannung“ heißen jetzt „Batterie“ und „Batterie Spannung“ (neue Entitäts-IDs
  `sensor.<gerät>_batterie…`); die Integration erkennt alte und neue Namen
- Firmware: „Kalibrierung Nullpunkt/Faktor“ sind jetzt Einstellungen statt Sensoren (direkt eintragbar); die alten Sensoren beim
  Gerät löschen
- Auswertung rechnet mit dem Rohwert statt mit dem gemeldeten Gewicht, damit die Firmware-Korrekturen die Vorschläge nicht verfälschen;
  Logdatei mit den Spalten `t_wach` und `korr` (alte Dateien werden beim Start umgestellt)

### Behoben
- Panel: Fehler beim Laden erscheinen lesbar statt als „[object Object]“; beim Start (Verbindung der App noch nicht bereit) lädt
  es bis zu zweimal neu
- Firmware: ohne Home Assistant startet die Waage im Wartungs- bzw. USB-Betrieb nicht mehr alle 15 min neu (`api: reboot_timeout: 0s`)
- Vorlagen holen die Firmware bei jedem Kompilieren neu (`refresh: 0s`); mit `1d` blieb ESPHome bis zu einen Tag beim alten Stand
- Firmware: ohne Akku (USB-Betrieb) zeigt „Akku“ 100 % statt „unbekannt“, damit Akku-Warnungen in HA nicht anschlagen; neuer
  Sensor „USB-Betrieb“, das Panel zeigt dann „USB“

## [1.0.0] - 2026-12-29

### Hinzugefügt
- Seitenpanel PROPAN-O-MAT im Glow-Design (Schrift Outfit eingebettet) mit Übersicht, Analyse, Kalibrierung und Protokoll;
  mehrere Waagen auswählbar
- Logdatei je Waage (CSV unter `<config>/propan_o_mat/`), Download, Übernahme aus dem Recorder
- Auswertung mit Empfehlungen: Rauschen, Streuung der Messzyklen, Einschwingen nach dem Aufwachen, Tagesgang,
  Temperatur- und Akkueinfluss, Ausreißer, fehlende Meldungen, Verbrauch
- Kalibrierhilfe mit Referenzgewichten (Vorschlag für Nullpunkt und Faktor, Fehler bei voller Flasche, Linearität)
- Installation über HACS (benutzerdefiniertes Repository)

[Unveröffentlicht]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.6...HEAD
[1.1.6]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.5...v1.1.6
[1.1.5]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.4...v1.1.5
[1.1.4]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.3...v1.1.4
[1.1.3]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.2...v1.1.3
[1.1.2]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.1...v1.1.2
[1.1.1]: https://github.com/weskona/propan-o-mat_ha/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/weskona/propan-o-mat_ha/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/weskona/propan-o-mat_ha/releases/tag/v1.0.0
