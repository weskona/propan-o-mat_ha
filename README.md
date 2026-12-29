# PROPAN-O-MAT für Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![Prüfen](https://github.com/weskona/propan-o-mat_ha/actions/workflows/validate.yml/badge.svg)](https://github.com/weskona/propan-o-mat_ha/actions/workflows/validate.yml)

Seitenpanel, Logdatei und Auswertung für die Gasflaschenwaage **PROPAN-O-MAT** (ESPHome). Die Integration protokolliert jede
Messung, wertet die Messqualität aus und sagt, wie die Wägung besser wird – dazu eine Kalibrierhilfe mit Referenzgewichten.

<img src="bilder/panel_uebersicht.png" width="820" alt="PROPAN-O-MAT-Panel, Übersicht">

## Installation über HACS

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=weskona&repository=propan-o-mat_ha&category=integration)

1. HACS → ⋮ → **Benutzerdefinierte Repositories** → `https://github.com/weskona/propan-o-mat_ha`, Typ **Integration** → Hinzufügen
   (oder den Knopf oben).
2. **PROPAN-O-MAT** suchen → Herunterladen → Home Assistant neu starten.
3. Einstellungen → Geräte & Dienste → Integration hinzufügen → **PROPAN-O-MAT**.

Updates zeigt HACS danach automatisch an. Ohne HACS: Ordner `custom_components/propan_o_mat` nach
`<config>/custom_components/` kopieren und neu starten.

**Voraussetzungen:** Home Assistant ab 2024.7, eine PROPAN-O-MAT-Waage über ESPHome eingebunden. Alle Waagen werden automatisch
gefunden (jedes Gerät mit dem Sensor „Waage Rohwert“). Für den Schalter „Waage wach halten“ braucht es den Helfer, den die Firmware
abfragt:

```yaml
input_boolean:
  gasflaschenwaage_wach:
    name: "Gasflaschenwaage wach halten"
    icon: mdi:sleep-off
```

## Was sie macht

- **Logdatei:** Jeder Messwert (Rohwert, brutto, Restgas, Akku, WLAN, optional Temperatur) und jedes Ereignis (aufgewacht/
  eingeschlafen, Referenz, Notiz, Flaschenwechsel) landet als Zeile in `<config>/propan_o_mat/<waage>.csv` (Semikolon,
  Dezimalpunkt). Download im Panel, ältere Werte lassen sich aus dem Recorder übernehmen. Aufbewahrung einstellbar (Standard
  400 Tage). Die Logdateien liegen außerhalb des Integrationsordners und bleiben bei Updates erhalten.
- **Auswertung** mit Empfehlungen:
  - *Rauschen* innerhalb einer Wachphase und *Streuung* von Messzyklus zu Messzyklus,
  - *Einschwingen nach dem Aufwachen* – wie weit der erste Wert (der im Schlafbetrieb gemeldet wird) neben dem eingeschwungenen
    liegt und nach wie vielen Sekunden er ruhig ist,
  - *Tagesgang* und *Temperatureinfluss* in g/K (mit einem Temperatursensor am Aufstellort), Einfluss der Akkuspannung,
  - Ausreißer, bleibende Anstiege ohne Flaschenwechsel, fehlende Meldungen, Verbrauch der aktuellen Flasche.
- **Kalibrierhilfe:** Bekannte Gewichte auflegen und „Referenz erfassen“ – ab zwei Gewichten (z. B. 0 und 10 kg) schlägt das Panel
  Nullpunkt und Faktor vor und zeigt den Fehler bei voller Flasche, ab drei auch die Linearität. Die Knöpfe „Waage nullen“ und
  „Waage kalibrieren“ der Firmware lassen sich direkt drücken.
- **Korrekturen in die Waage übernehmen:** Kalibrierung, Einschwingkorrektur (Größe und Zeitkonstante) und Temperaturausgleich
  (g/K, Bezugstemperatur) schlägt die Auswertung vor; „In die Waage übernehmen“ schreibt sie in die Firmware. Schläft die Waage,
  merkt sich die Integration die Werte und schreibt sie beim nächsten Aufwachen. Die Waage rechnet danach selbst – Display und
  Messwerte sind korrigiert, auch ohne Home Assistant. Die Auswertung rechnet mit dem Rohwert, die Vorschläge sind also absolute Werte.

| Analyse | Kalibrierung | Protokoll | Handy |
|:---:|:---:|:---:|:---:|
| <img src="bilder/panel_analyse.png" width="260" alt="Analyse"> | <img src="bilder/panel_kalibrierung.png" width="260" alt="Kalibrierung"> | <img src="bilder/panel_protokoll.png" width="260" alt="Protokoll"> | <img src="bilder/panel_handy.png" width="110" alt="Handy"> |

Bilder mit Beispieldaten.

## ESPHome-Firmware aktuell halten

Unter [`esphome/`](esphome) liegt die Firmware der Waage, in [`esphome/vorlagen/`](esphome/vorlagen) je Display-Variante eine
Gerätedatei, die sie als [Remote Package](https://esphome.io/components/packages/) direkt aus diesem Repository lädt:

```yaml
substitutions:
  wifi_ssid: !secret wifi_ssid
  wifi_password: !secret wifi_password
  epd_model: 2.90inv2-r2

packages:
  propan_o_mat:
    url: https://github.com/weskona/propan-o-mat_ha
    ref: main                    # fester Stand: Release-Tag, z. B. v1.1.0
    refresh: 0s                  # bei jedem Kompilieren neuesten Stand holen
    files:
      - esphome/gasflaschenwaage.yaml
```

1. Passende Vorlage in den ESPHome-Konfigurationsordner legen, `secrets.yaml` mit `wifi_ssid` / `wifi_password` anlegen.
2. Erstes Flashen per USB, danach OTA.
3. **Update:** In HA „Waage wach halten“ einschalten, im ESPHome-Dashboard **Install → Wirelessly** – ESPHome holt den neuesten
   Stand bei jedem Kompilieren selbst (`refresh: 0s`; „Clean Build Files“ leert diesen Cache nicht). Einstellungen und Kalibrierung bleiben erhalten.

| Vorlage | Display |
|---|---|
| `gasflaschenwaage-v2.yaml` | Waveshare 2,9" V2 (schwarz/weiß) – Standard |
| `gasflaschenwaage-v2-alt.yaml` | Waveshare 2,9" V2, älterer Treiber (bei Bildfehlern) |
| `gasflaschenwaage-b-v3.yaml` | Waveshare 2,9" (B) V3 (rot/schwarz/weiß) |
| `gasflaschenwaage-test-esp32.yaml` | Testaufbau ESP32-DevKitC ohne Hauptplatine |

## Für eine gute Auswertung

- Ein paar Mal „Waage wach halten“ für 2–3 Minuten einschalten, am besten nach längerem Schlaf – daraus entsteht die Einschwingkurve.
- Unter *Einstellungen* (Zahnrad im Panel) einen Temperatursensor am Aufstellort wählen – und denselben Sensor in der Gerätedatei der
  Waage eintragen (`substitutions: temperatur_sensor: sensor.…`), damit die Waage den Temperaturausgleich selbst rechnen kann.
- Mit 2–3 bekannten Gewichten (0 kg und 5–15 kg) Referenzen erfassen.
- Änderungen an der Waage als Notiz eintragen (z. B. „Platte nachgezogen“) – sie erscheinen als Markierung im Verlauf.

Die Auswertung (`analyse.py`) ist reines Python und läuft auch ohne Home Assistant auf einer heruntergeladenen Logdatei.

## English

Home Assistant integration for the PROPAN-O-MAT gas bottle scale (ESPHome): a sidebar panel with a per-scale CSV log, an analysis
of measurement quality (noise, settling after wake-up, daily and temperature drift, outliers) with recommendations, and a
calibration helper using reference weights. Install via HACS as a custom repository (category *Integration*). The UI is German.
The ESPHome firmware of the scale lives in `esphome/`; the device templates in `esphome/vorlagen/` load it as a remote package,
so a wireless install from the ESPHome dashboard always pulls the latest version.

## Lizenz

MIT, siehe [LICENSE](LICENSE). Schriften Outfit (Panel) und Roboto Condensed (Firmware): SIL Open Font License 1.1. Design nach dem Vorbild von
[Glow Dashboard](https://github.com/deepblue120/glow-dashboard).
