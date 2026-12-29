"""Protokolldatei je Waage: CSV im HA-Konfigurationsordner unter propan_o_mat/<name>.csv.

Semikolon als Trennzeichen und Dezimalpunkt, eine Zeile je Messwert oder Ereignis – lässt sich in Excel/LibreOffice
öffnen (Import mit Trennzeichen „;“) und mit `analyse.py` auswerten.
"""

from __future__ import annotations

import csv
import os
import time
from datetime import datetime

SPALTEN = ["zeit", "ts", "typ", "roh", "brutto", "rest", "akku_v", "wlan", "temp", "wert", "n", "notiz", "t_wach", "korr"]
ZAHLEN = {"ts", "roh", "brutto", "rest", "akku_v", "wlan", "temp", "wert", "n", "t_wach", "korr"}
# t_wach: Sekunden seit dem Wecken (Firmware „Zeit seit Wecken“), korr: von der Firmware abgezogene Korrektur in g


def _zahl(x):
    if x in (None, "", "nan", "unknown", "unavailable"):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def lese_csv(pfad, seit_ts=None):
    if not os.path.exists(pfad):
        return []
    zeilen = []
    with open(pfad, newline="", encoding="utf-8") as f:
        for z in csv.DictReader(f, delimiter=";"):
            ts = _zahl(z.get("ts"))
            if ts is None or (seit_ts is not None and ts < seit_ts):
                continue
            zeile = {k: (_zahl(v) if k in ZAHLEN else (v or None)) for k, v in z.items() if k in SPALTEN}
            zeilen.append(zeile)
    return zeilen


def schreibe_zeilen(pfad, zeilen):
    """Zeilen anhängen (legt Datei und Kopfzeile bei Bedarf an)"""
    os.makedirs(os.path.dirname(os.path.abspath(pfad)), exist_ok=True)
    _kopf_anpassen(pfad)
    neu = not os.path.exists(pfad) or os.path.getsize(pfad) == 0
    with open(pfad, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN, delimiter=";", extrasaction="ignore")
        if neu:
            w.writeheader()
        for z in zeilen:
            z = dict(z)
            z.setdefault("zeit", datetime.fromtimestamp(z["ts"]).isoformat(timespec="seconds"))
            w.writerow({k: ("" if z.get(k) is None else z.get(k)) for k in SPALTEN})


def _kopf_anpassen(pfad):
    """Ältere Datei mit weniger Spalten einmalig auf die aktuelle Kopfzeile umschreiben (sonst verrutschen die Spalten)"""
    if not os.path.exists(pfad) or os.path.getsize(pfad) == 0:
        return
    with open(pfad, encoding="utf-8") as f:
        kopf = f.readline().strip().split(";")
    if kopf == SPALTEN:
        return
    zeilen = lese_csv(pfad)
    tmp = pfad + ".kopf"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN, delimiter=";", extrasaction="ignore")
        w.writeheader()
        for z in zeilen:
            w.writerow({k: ("" if z.get(k) is None else z.get(k)) for k in SPALTEN})
    os.replace(tmp, pfad)


def kuerzen(pfad, max_tage):
    """Zeilen älter als max_tage entfernen (beim Start, damit die Datei nicht endlos wächst)"""
    if not os.path.exists(pfad):
        return 0
    grenze = time.time() - max_tage * 86400
    zeilen = lese_csv(pfad)
    behalten = [z for z in zeilen if z["ts"] >= grenze]
    if len(behalten) == len(zeilen):
        return 0
    tmp = pfad + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    schreibe_zeilen(tmp, behalten)
    os.replace(tmp, pfad)
    return len(zeilen) - len(behalten)


def zusammenfuehren(pfad, neue):
    """Zeilen (z. B. aus dem Recorder) einsortieren, Dubletten (gleiche Zeit und Typ) überspringen"""
    alt = lese_csv(pfad)
    schon = {(round(z["ts"], 1), z.get("typ")) for z in alt}
    dazu = [z for z in neue if (round(z["ts"], 1), z.get("typ")) not in schon]
    if not dazu:
        return 0
    alle = sorted(alt + dazu, key=lambda z: z["ts"])
    tmp = pfad + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    schreibe_zeilen(tmp, alle)
    os.replace(tmp, pfad)
    return len(dazu)
