"""Auswertung der Messprotokolle einer PROPAN-O-MAT-Waage.

Reines Python ohne Home-Assistant-Abhängigkeit, damit es sich auch außerhalb von HA testen lässt
(`python -m propan_o_mat.analyse protokoll.csv`).

Eingabe: Zeilen des Protokolls (siehe `protokoll.py`), je Zeile ein dict mit
  ts (Unix-Zeit), typ ("messung", "wach", "schlaf", "referenz", "notiz", "flaschenwechsel"),
  roh (HX711-Rohwert), brutto (kg), rest (kg), akku_v (V), wlan (dBm), temp (°C, optional), wert (kg bei Referenz), notiz,
  t_wach (s seit dem Wecken, Firmware „Zeit seit Wecken“), korr (von der Firmware abgezogene Korrektur, g).

Gerechnet wird mit dem Rohwert und der aktuellen Kalibrierung, also ohne die Korrekturen der Firmware: Die Vorschläge
(Einschwingkorrektur, Temperaturkoeffizient) sind damit absolute Werte und lassen sich direkt in die Waage übernehmen.

Ausgabe: ein JSON-fähiges dict mit Kennzahlen, Reihen für die Diagramme und Empfehlungen.
"""

from __future__ import annotations

import math
import statistics
from bisect import bisect_left

# Grenzen und Annahmen
SITZUNG_LUECKE_S = 90          # mehr als 90 s ohne Wert = neue Wachphase (falls kein wach/schlaf-Eintrag)
EINSCHWING_BIN_S = 5           # Breite der Zeitfenster für die Einschwingkurve
EINSCHWING_MAX_S = 90          # so weit wird die Einschwingkurve ausgewertet
EINSCHWING_MIN_DAUER_S = 40    # nur Wachphasen, die mindestens so lang sind
FLASCHENWECHSEL_KG = 1.0       # Sprung nach oben, ab dem eine neue Flasche angenommen wird
ANSTIEG_KG = 0.15              # bleibender Anstieg ohne Flaschenwechsel (Drift, Kriechen, Wind, Schnee …)
MIN_RAUSCHEN_KG = 0.005        # Untergrenze, damit Schwellen nicht auf 0 fallen


# ------------------------------------------------------------------ kleine Statistik-Helfer
def _median(xs):
    return statistics.median(xs) if xs else None


def _mad_sigma(xs):
    """robuste Standardabweichung (1,4826 × MAD)"""
    if len(xs) < 3:
        return None
    m = statistics.median(xs)
    return 1.4826 * statistics.median([abs(x - m) for x in xs])


def _diff_sigma(xs):
    """Rauschen aus aufeinanderfolgenden Differenzen (unempfindlich gegen langsame Trends)"""
    if len(xs) < 4:
        return None
    d = [b - a for a, b in zip(xs, xs[1:])]
    s = _mad_sigma(d)
    return None if s is None else s / math.sqrt(2)


def _linreg(xs, ys, min_n=3):
    """kleinste Quadrate y = a + b·x, gibt (a, b, r) zurück"""
    n = len(xs)
    if n < min_n:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx <= 0:
        return None
    b = sxy / sxx
    r = sxy / math.sqrt(sxx * syy) if syy > 0 else 0.0
    return my - b * mx, b, r


def _theil_sen(xs, ys, max_punkte=400):
    """robuste Steigung (Median aller paarweisen Steigungen)"""
    if len(xs) < 3:
        return None
    if len(xs) > max_punkte:                   # ausdünnen, sonst wird es quadratisch teuer
        schritt = len(xs) / max_punkte
        idx = [int(i * schritt) for i in range(max_punkte)]
        xs, ys = [xs[i] for i in idx], [ys[i] for i in idx]
    st = [(ys[j] - ys[i]) / (xs[j] - xs[i]) for i in range(len(xs)) for j in range(i + 1, len(xs)) if xs[j] != xs[i]]
    return statistics.median(st) if st else None


def _runde(x, n=3):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(x, n)


# ------------------------------------------------------------------ Aufbereitung
def _kg_umrechnung(rows, offset, faktor):
    """Liefert eine Funktion roh -> kg. Bevorzugt die aktuelle Kalibrierung, sonst aus den Daten geschätzt."""
    if offset is not None and faktor and abs(faktor) >= 1:
        return lambda r: (r - offset) / faktor, faktor
    paare = [(z["roh"], z["brutto"]) for z in rows if z.get("roh") is not None and z.get("brutto") is not None]
    fit = _linreg([p[0] for p in paare], [p[1] for p in paare]) if len(paare) >= 10 else None
    if fit and abs(fit[1]) > 1e-9:
        a, b, _ = fit
        return lambda r: a + b * r, 1 / b
    return None, None


def _wert_kg(z, umrechnung):
    """Gewicht ohne Firmware-Korrekturen: aus dem Rohwert, nur ohne Rohwert/Kalibrierung das gemeldete Gewicht"""
    if z.get("roh") is not None and umrechnung:
        return umrechnung(z["roh"])
    if z.get("brutto") is not None:
        return z["brutto"] + (z.get("korr") or 0) / 1000
    return None


def sitzungen_bilden(rows, umrechnung=None):
    """Messwerte in Wachphasen gruppieren: wach/schlaf-Einträge oder Lücken > SITZUNG_LUECKE_S."""
    sitzungen, akt = [], None
    letzte_ts = None
    for z in rows:
        typ = z.get("typ")
        if typ == "wach":
            if akt and akt["werte"]:
                sitzungen.append(akt)
            akt = {"start": z["ts"], "werte": []}
            letzte_ts = z["ts"]
            continue
        if typ == "schlaf":
            if akt and akt["werte"]:
                sitzungen.append(akt)
            akt = None
            continue
        if typ != "messung":
            continue
        kg = _wert_kg(z, umrechnung)
        if kg is None:
            continue
        if akt is None or (letzte_ts is not None and z["ts"] - letzte_ts > SITZUNG_LUECKE_S):
            if akt and akt["werte"]:
                sitzungen.append(akt)
            akt = {"start": z["ts"], "werte": []}
        akt["werte"].append((z["ts"], kg, z))
        letzte_ts = z["ts"]
    if akt and akt["werte"]:
        sitzungen.append(akt)
    for s in sitzungen:
        ts = [w[0] for w in s["werte"]]
        kg = [w[1] for w in s["werte"]]
        s["n"] = len(kg)
        s["dauer"] = ts[-1] - s["start"]
        s["erster"] = kg[0]
        s["median"] = statistics.median(kg)
        s["sigma"] = _diff_sigma(kg)
        # Wert, der im Schlafbetrieb gemeldet wird: der erste nach dem Aufwachen
        s["wert"] = kg[0] if len(kg) < 5 else statistics.median(kg[-max(3, len(kg) // 3):])
        akku = [w[2].get("akku_v") for w in s["werte"] if w[2].get("akku_v") is not None]
        s["akku_v"] = statistics.median(akku) if akku else None
        temp = [w[2].get("temp") for w in s["werte"] if w[2].get("temp") is not None]
        s["temp"] = statistics.median(temp) if temp else None
    return sitzungen


# ------------------------------------------------------------------ Teil-Auswertungen
def _exp_fit(punkte, rauschen):
    """Abweichung(t) = A · e^(−t/τ) an Punkte (t, abw) anpassen: τ per Gitter, A jeweils per kleinsten Quadraten."""
    if len(punkte) < 10:
        return None
    sse0 = sum(y * y for _, y in punkte)
    best = None
    tau = 1.0
    while tau <= 60:
        e = [math.exp(-t / tau) for t, _ in punkte]
        nenner = sum(x * x for x in e)
        if nenner > 0:
            a = sum(x * y for x, (_, y) in zip(e, punkte)) / nenner
            sse = sum((y - a * x) ** 2 for x, (_, y) in zip(e, punkte))
            if best is None or sse < best[2]:
                best = (a, tau, sse)
        tau += 0.5
    if best is None or sse0 <= 0:
        return None
    a, tau, sse = best
    erklaert = 1 - sse / sse0
    deutlich = erklaert > 0.3 and abs(a) > max(2 * (rauschen or 0), 0.01)
    return {"a_kg": _runde(a, 4), "tau_s": tau, "erklaert": _runde(erklaert, 3), "deutlich": deutlich}


def _einschwingen(sitzungen, rauschen):
    lange = [s for s in sitzungen if s["dauer"] >= EINSCHWING_MIN_DAUER_S and s["n"] >= 12]
    if not lange:
        return None
    n_bins = EINSCHWING_MAX_S // EINSCHWING_BIN_S
    summen = [[] for _ in range(n_bins)]
    erste = []
    punkte = []                  # (t seit Wecken, Abweichung) – nur mit „Zeit seit Wecken“ aus der Firmware
    mit_wachzeit = 0
    for s in lange:
        grenze = s["start"] + s["dauer"] * 0.6
        ende = [kg for t, kg, _ in s["werte"] if t >= grenze]
        if len(ende) < 3:
            continue
        ziel = statistics.median(ende)
        erste.append(s["werte"][0][1] - ziel)
        # Zeit seit dem Wecken aus der Firmware, sonst seit Beginn der Wachphase in HA (erster Wert kommt erst nach dem WLAN)
        wz = [z.get("t_wach") for _, _, z in s["werte"]]
        nutze_wz = sum(x is not None for x in wz) >= 0.8 * len(wz) and wz[0] is not None and wz[0] < 60
        mit_wachzeit += nutze_wz
        for (t, kg, z), w in zip(s["werte"], wz):
            tt = w if nutze_wz else t - s["start"]
            if tt is None:
                continue
            i = int(tt // EINSCHWING_BIN_S)
            if 0 <= i < n_bins:
                summen[i].append(kg - ziel)
            if nutze_wz and tt <= EINSCHWING_MAX_S:
                punkte.append((tt, kg - ziel))
    kurve = [{"t": i * EINSCHWING_BIN_S, "abw": _runde(statistics.mean(v), 4), "n": len(v)} if v else
             {"t": i * EINSCHWING_BIN_S, "abw": None, "n": 0} for i, v in enumerate(summen)]
    schwelle = max(2 * (rauschen or 0), 0.02)
    einschwingzeit = None
    gueltig = [k for k in kurve if k["abw"] is not None]
    for i, k in enumerate(gueltig):
        if all(abs(x["abw"]) <= schwelle for x in gueltig[i:]):
            einschwingzeit = k["t"]
            break
    fit = _exp_fit(punkte, rauschen) if mit_wachzeit >= 2 else None
    return {
        "sitzungen": len(lange),
        "mit_wachzeit": mit_wachzeit,
        "modell": fit,
        # Vorschlag für die Firmware (Einschwingkorrektur in g, Zeitkonstante in s); 0 g, wenn kein deutlicher Effekt
        "vorschlag": ({"ein_korr": round(fit["a_kg"] * 1000) if fit["deutlich"] else 0, "ein_tau": fit["tau_s"]}
                      if fit else None),
        "kurve": kurve,
        "schwelle_kg": _runde(schwelle, 4),
        "einschwingzeit_s": einschwingzeit,
        "erster_wert_abw_kg": _runde(statistics.mean(erste), 4) if erste else None,
        "erster_wert_abw_max_kg": _runde(max(erste, key=abs), 4) if erste else None,
    }


def _ausreisser(sitzungen, rauschen):
    schwelle = max(6 * (rauschen or MIN_RAUSCHEN_KG), 0.05)
    n = gesamt = 0
    beispiele = []
    for s in sitzungen:
        kg = [w[1] for w in s["werte"]]
        gesamt += len(kg)
        if len(kg) < 5:
            continue
        for i in range(len(kg)):
            fenster = kg[max(0, i - 2): i + 3]
            if abs(kg[i] - statistics.median(fenster)) > schwelle:
                n += 1
                if len(beispiele) < 10:
                    beispiele.append({"ts": s["werte"][i][0], "kg": _runde(kg[i]), "abw": _runde(kg[i] - statistics.median(fenster))})
    return {"anzahl": n, "anteil": _runde(n / gesamt, 4) if gesamt else None, "schwelle_kg": _runde(schwelle), "beispiele": beispiele}


def _segmente(punkte, ereignisse):
    """Zeitreihe (ts, kg) an Flaschenwechseln teilen (erkannt oder von Hand eingetragen)."""
    wechsel_hand = sorted(e["ts"] for e in ereignisse if e.get("typ") == "flaschenwechsel")
    segmente, akt, wechsel, anstiege = [], [], [], []
    for i, (t, kg, extra) in enumerate(punkte):
        if akt:
            sprung = kg - akt[-1][1]
            hand = any(akt[-1][0] < w <= t for w in wechsel_hand)
            if sprung > FLASCHENWECHSEL_KG or hand:
                wechsel.append({"ts": t, "vorher": _runde(akt[-1][1]), "nachher": _runde(kg), "von_hand": hand})
                segmente.append(akt)
                akt = []
            elif sprung > ANSTIEG_KG:
                # bleibt der Anstieg auch beim nächsten Wert, ist es kein einzelner Ausreißer
                if i + 1 < len(punkte) and punkte[i + 1][1] - akt[-1][1] > ANSTIEG_KG:
                    anstiege.append({"ts": t, "kg": _runde(sprung)})
        akt.append((t, kg, extra))
    if akt:
        segmente.append(akt)
    return segmente, wechsel, anstiege


def _residuen(segment, halbfenster_s=12 * 3600):
    """Abweichung jedes Punkts von einer Geraden durch alle Punkte ±12 h im selben Flaschen-Segment.

    Eine Gerade statt eines gleitenden Medians: Der Verbrauch macht die Reihe monoton fallend, ein Median läge dann immer
    auf dem Punkt selbst und würde Tagesgang und Temperatureinfluss verschlucken.
    """
    ts = [p[0] for p in segment]
    res = []
    for t, kg, extra in segment:
        a, b = bisect_left(ts, t - halbfenster_s), bisect_left(ts, t + halbfenster_s)
        # nur Punkte mit vollem Fenster auf beiden Seiten
        if b - a < 8 or ts[a] > t - 0.8 * halbfenster_s or ts[b - 1] < t + 0.8 * halbfenster_s:
            continue
        fit = _linreg([(p[0] - t) / 3600 for p in segment[a:b]], [p[1] for p in segment[a:b]])
        if fit:
            res.append((t, kg - fit[0], extra))
    return res


def _tagesgang(residuen, utc_offset_s):
    stunden = [[] for _ in range(24)]
    for t, r, _ in residuen:
        h = int(((t + utc_offset_s) % 86400) // 3600)
        stunden[h].append(r)
    profil = [_runde(statistics.mean(v), 4) if len(v) >= 2 else None for v in stunden]
    gueltig = [p for p in profil if p is not None]
    if len(gueltig) < 12:
        return {"profil": profil, "amplitude_kg": None}
    return {"profil": profil, "amplitude_kg": _runde(max(gueltig) - min(gueltig), 4)}


def _einfluss(residuen, schluessel, einheit, min_spanne):
    paare = [(extra.get(schluessel), r) for _, r, extra in residuen if extra.get(schluessel) is not None]
    if len(paare) < 20:
        return None
    xs, ys = [p[0] for p in paare], [p[1] for p in paare]
    if max(xs) - min(xs) < min_spanne:
        return {"n": len(paare), "spanne": _runde(max(xs) - min(xs), 2), "steigung": None, "r": None, "einheit": einheit,
                "hinweis": "Spanne zu klein für eine Aussage"}
    fit = _linreg(xs, ys)
    if not fit:
        return None
    _, b, r = fit
    return {"n": len(paare), "spanne": _runde(max(xs) - min(xs), 2), "steigung": _runde(b, 5), "r": _runde(r, 3), "einheit": einheit,
            "effekt_kg": _runde(b * (max(xs) - min(xs)), 3), "mittel": _runde(sum(xs) / len(xs), 2)}


def _kalibrierung(ereignisse, offset, faktor):
    refs = [e for e in ereignisse if e.get("typ") == "referenz" and e.get("wert") is not None and e.get("roh") is not None]
    if not refs:
        return None
    temps = [e["temp"] for e in refs if e.get("temp") is not None]
    punkte = [{"ts": e["ts"], "kg": e["wert"], "roh": e["roh"],
               "gemessen_kg": _runde((e["roh"] - offset) / faktor, 3) if offset is not None and faktor else None,
               "n": e.get("n")} for e in refs]
    for p in punkte:
        p["fehler_kg"] = _runde(p["gemessen_kg"] - p["kg"], 3) if p["gemessen_kg"] is not None else None
    erg = {"punkte": punkte, "offset_aktuell": offset, "faktor_aktuell": faktor,
           "temp_mittel": _runde(sum(temps) / len(temps), 1) if temps else None}
    gewichte = {round(p["kg"], 3) for p in punkte}
    if len(gewichte) >= 2:
        fit = _linreg([p["kg"] for p in punkte], [p["roh"] for p in punkte], min_n=2)
        if fit:
            a, b, r = fit
            linear = [p["roh"] - (a + b * p["kg"]) for p in punkte]
            erg.update(offset_vorschlag=_runde(a, 1), faktor_vorschlag=_runde(b, 2))
            if len(gewichte) >= 3 and b:           # Linearität und r erst ab drei verschiedenen Gewichten aussagekräftig
                erg.update(r=_runde(r, 6), linearitaet_kg=_runde(max(abs(x) for x in linear) / abs(b), 3))
            if offset is not None and faktor:
                # Fehler der jetzigen Kalibrierung bei voller 11-kg-Flasche (ca. 24 kg brutto)
                erg["fehler_bei_24kg"] = _runde(((a + b * 24) - offset) / faktor - 24, 3)
    elif offset is not None and faktor:
        p = max(punkte, key=lambda q: abs(q["kg"]))
        if abs(p["kg"]) > 0.5:
            erg["faktor_vorschlag"] = _runde((p["roh"] - offset) / p["kg"], 2)
            erg["hinweis"] = "Nur ein Referenzgewicht: Faktor unter der Annahme berechnet, dass der Nullpunkt stimmt."
    if faktor and erg.get("faktor_vorschlag"):
        abw = erg["faktor_vorschlag"] / faktor - 1
        erg["faktor_abweichung"] = _runde(abw, 4)
        if abs(abw) > 0.3:
            erg["plausibel"] = False
            erg["hinweis"] = (f"Der vorgeschlagene Faktor weicht um {abw * 100:+.0f} % vom jetzigen ab – das ist kaum eine "
                              "Kalibrierfrage. Stimmt das eingetragene Gewicht, war die Waage bis auf das Gewicht leer (Flasche "
                              "herunter?), und wurde lange genug gewartet? Falsche Referenzen in der CSV-Datei löschen.")
    return erg


def _ausfaelle(sitzungen):
    if len(sitzungen) < 4:
        return None
    luecken = [b["start"] - a["start"] for a, b in zip(sitzungen, sitzungen[1:])]
    takt = statistics.median(luecken)
    if takt <= 0:
        return None
    fehlend = sum(max(0, round(l / takt) - 1) for l in luecken if l > 1.8 * takt)
    return {"takt_min": _runde(takt / 60, 1), "fehlende_meldungen": fehlend,
            "groesste_luecke_h": _runde(max(luecken) / 3600, 1)}


def _ausduennen(punkte, max_n=600):
    if len(punkte) <= max_n:
        return punkte
    schritt = len(punkte) / max_n
    return [punkte[int(i * schritt)] for i in range(max_n)] + [punkte[-1]]


# ------------------------------------------------------------------ Hauptfunktion
def auswerten(rows, *, offset=None, faktor=None, leergewicht=None, utc_offset_s=0, jetzt=None):
    rows = sorted((z for z in rows if z.get("ts") is not None), key=lambda z: z["ts"])
    ereignisse = [z for z in rows if z.get("typ") in ("referenz", "notiz", "flaschenwechsel", "korrektur")]
    messungen = [z for z in rows if z.get("typ") == "messung"]
    umrechnung, faktor_eff = _kg_umrechnung(messungen, offset, faktor)
    sitzungen = sitzungen_bilden(rows, umrechnung)

    erg = {
        "anzahl_messungen": len(messungen),
        "anzahl_sitzungen": len(sitzungen),
        "von": rows[0]["ts"] if rows else None,
        "bis": rows[-1]["ts"] if rows else None,
        "faktor": faktor_eff,
        "empfehlungen": [],
    }
    if not sitzungen:
        erg["empfehlungen"].append({"stufe": "info", "titel": "Noch keine Messwerte",
                                    "text": "Das Protokoll ist leer. Waage wach halten oder den Verlauf aus dem Recorder übernehmen."})
        return erg

    # Rauschen innerhalb einer Wachphase (Waage wach, Werte alle 2,8 s)
    sig = [s["sigma"] for s in sitzungen if s["sigma"] is not None and s["n"] >= 5]
    rauschen = _median(sig)
    # Streuung von Messzyklus zu Messzyklus (Schlafbetrieb): erster Wert jeder Wachphase
    zyklen = [(s["start"], s["erster"]) for s in sitzungen]
    d = [b[1] - a[1] for a, b in zip(zyklen, zyklen[1:]) if b[0] - a[0] < 3 * 3600 and abs(b[1] - a[1]) < 0.5]
    streuung = (_mad_sigma(d) / math.sqrt(2)) if len(d) >= 4 and _mad_sigma(d) is not None else None
    erg["rauschen_wach_kg"] = _runde(rauschen, 4)
    erg["streuung_zyklen_kg"] = _runde(streuung, 4)
    if faktor_eff:
        erg["rauschen_wach_roh"] = _runde(rauschen * abs(faktor_eff), 1) if rauschen is not None else None

    erg["einschwingen"] = _einschwingen(sitzungen, rauschen)
    erg["ausreisser"] = _ausreisser(sitzungen, rauschen)

    punkte = [(s["start"], s["wert"], {"akku_v": s["akku_v"], "temp": s["temp"]}) for s in sitzungen]
    segmente, wechsel, anstiege = _segmente(punkte, ereignisse)
    erg["flaschenwechsel"] = wechsel
    erg["anstiege"] = anstiege[-20:]
    erg["anzahl_anstiege"] = len(anstiege)
    residuen = [r for seg in segmente for r in _residuen(seg)]
    erg["tagesgang"] = _tagesgang(residuen, utc_offset_s)
    erg["einfluss_temperatur"] = _einfluss(residuen, "temp", "kg/K", 3.0)
    t_e = erg["einfluss_temperatur"]
    if t_e and t_e.get("steigung") is not None:
        # Vorschlag für die Firmware; Bezugstemperatur = mittlere Temperatur, damit sich der Mittelwert nicht verschiebt.
        # Erst ab deutlichem Zusammenhang, sonst 0 (kein Ausgleich).
        deutlich = abs(t_e.get("r") or 0) >= 0.4 and abs(t_e["steigung"]) * 1000 >= 0.5
        t_e["vorschlag"] = {"temp_k": round(t_e["steigung"] * 1000, 1) if deutlich else 0.0, "temp_ref": t_e["mittel"]}
    erg["einfluss_akku"] = _einfluss(residuen, "akku_v", "kg/V", 0.1)
    erg["streuung_residuen_kg"] = _runde(_mad_sigma([r for _, r, _ in residuen]), 4) if len(residuen) >= 10 else None

    # Verbrauch der aktuellen Flasche (letzte 7 Tage, robust)
    seg = segmente[-1]
    ende = seg[-1][0]
    letzte = [(t, kg) for t, kg, _ in seg if t >= ende - 7 * 86400]
    steigung = _theil_sen([t / 86400 for t, _ in letzte], [kg for _, kg in letzte]) if len(letzte) >= 6 else None
    erg["verbrauch_kg_tag"] = _runde(-steigung, 3) if steigung is not None else None
    erg["aktuell_kg"] = _runde(seg[-1][1], 3)
    if leergewicht is not None:
        erg["aktuell_rest_kg"] = _runde(max(0.0, seg[-1][1] - leergewicht), 3)

    erg["kalibrierung"] = _kalibrierung(ereignisse, offset, faktor)
    erg["ausfaelle"] = _ausfaelle(sitzungen)

    # Reihen für die Diagramme
    erg["verlauf"] = [[_runde(t, 0), _runde(kg, 3)] for t, kg, _ in _ausduennen(punkte)]
    alle = [(z["ts"], _wert_kg(z, umrechnung)) for z in messungen]
    erg["rohverlauf"] = [[_runde(t, 1), _runde(kg, 3)] for t, kg in _ausduennen([a for a in alle if a[1] is not None], 1500)]
    erg["sitzungen"] = [{
        "start": s["start"], "n": s["n"], "dauer_s": _runde(s["dauer"], 0), "erster_kg": _runde(s["erster"]),
        "median_kg": _runde(s["median"]), "sigma_kg": _runde(s["sigma"], 4),
        "drift_kg": _runde(s["werte"][-1][1] - s["werte"][0][1]) if s["n"] > 1 else None,
        "akku_v": _runde(s["akku_v"], 2), "temp": _runde(s["temp"], 1),
    } for s in sitzungen[-40:]][::-1]
    erg["ereignisse"] = [{"ts": e["ts"], "typ": e["typ"], "wert": e.get("wert"), "notiz": e.get("notiz")} for e in ereignisse][-50:][::-1]
    erg["empfehlungen"] = empfehlungen(erg)
    return erg


# ------------------------------------------------------------------ Empfehlungen
def empfehlungen(e):
    tipps = []

    def tipp(stufe, titel, text):
        tipps.append({"stufe": stufe, "titel": titel, "text": text})

    r, s = e.get("rauschen_wach_kg"), e.get("streuung_zyklen_kg")
    if r is not None:
        if r > 0.05:
            tipp("warnung", "Starkes Rauschen im Wachbetrieb",
                 f"Die Werte schwanken innerhalb einer Wachphase um ±{r * 1000:.0f} g. Prüfen: Schirm des GX16-Kabels nur an der "
                 "Hauptplatine aufgelegt, Litzen der Waagenleitung verdrillt, Steckkontakte J5/Combinator fest, kein Netzteil mit "
                 "Störungen (USB). In der Firmware kann das Medianfenster des HX711 von 7 auf 11 Werte erhöht werden.")
        elif r > 0.02:
            tipp("info", "Rauschen in Ordnung",
                 f"±{r * 1000:.0f} g innerhalb einer Wachphase – für die Restgasanzeige ausreichend. Ein größeres Medianfenster "
                 "(z. B. 11 statt 7) würde es weiter senken, kostet aber Wachzeit.")
        else:
            tipp("ok", "Rauschen sehr gering", f"Nur ±{r * 1000:.0f} g innerhalb einer Wachphase.")
    if s is not None and r is not None and s > max(3 * r, 0.03):
        tipp("warnung", "Messzyklen streuen stärker als das Rauschen",
             f"Von Messung zu Messung (Schlafbetrieb) springen die Werte um ±{s * 1000:.0f} g, innerhalb einer Wachphase nur "
             f"±{r * 1000:.0f} g. Ursache ist meist das Einschwingen nach dem Aufwachen (siehe unten) oder Temperatur.")

    ein = e.get("einschwingen")
    if ein and ein.get("erster_wert_abw_kg") is not None:
        a = ein["erster_wert_abw_kg"]
        tz = ein.get("einschwingzeit_s")
        if abs(a) > ein["schwelle_kg"]:
            txt = (f"Der erste Wert nach dem Aufwachen liegt im Mittel {a * 1000:+.0f} g neben dem eingeschwungenen Wert "
                   f"(aus {ein['sitzungen']} langen Wachphasen).")
            if tz is not None:
                txt += f" Nach ca. {tz} s liegt die Abweichung unter {ein['schwelle_kg'] * 1000:.0f} g."
            v = ein.get("vorschlag")
            if v and v["ein_korr"]:
                txt += (f" Die Waage kann das selbst ausgleichen: Einschwingkorrektur {v['ein_korr']:+d} g mit Zeitkonstante "
                        f"{v['ein_tau']:g} s – im Panel unter Analyse → Einschwingen „In die Waage übernehmen“.")
            elif not ein.get("mit_wachzeit"):
                txt += (" Für einen Korrekturvorschlag braucht es Wachphasen mit „Zeit seit Wecken“ (aktuelle Firmware): "
                        "2–3× „Waage wach halten“ für 2–3 min, am besten nach längerem Schlaf. Im USB-Betrieb ohne Akku "
                        "schläft die Waage nicht – dann gibt es kein Einschwingen nach dem Aufwachen.")
            tipp("warnung", "Einschwingen nach dem Aufwachen", txt)
        else:
            tipp("ok", "Kein Einschwingen nötig",
                 f"Der erste Wert nach dem Aufwachen weicht im Mittel nur {a * 1000:+.0f} g ab.")
    elif e.get("anzahl_sitzungen", 0) > 0:
        tipp("info", "Einschwingen noch nicht messbar",
             "Für die Einschwingkurve braucht es Wachphasen von mindestens 40 s. Dazu „Waage wach halten“ einschalten, "
             "ein paar Minuten warten und wieder ausschalten – am besten mehrmals, auch nach längerem Schlaf.")

    aus = e.get("ausreisser")
    if aus and aus.get("anteil") and aus["anteil"] > 0.01:
        tipp("warnung", "Ausreißer",
             f"{aus['anzahl']} einzelne Werte weichen um mehr als {aus['schwelle_kg'] * 1000:.0f} g vom Umfeld ab "
             f"({aus['anteil'] * 100:.1f} %). Hinweis auf Wackelkontakt, Funkstörung oder mechanisches Anstoßen.")

    tg = e.get("tagesgang") or {}
    if tg.get("amplitude_kg") is not None and tg["amplitude_kg"] > 0.05:
        tipp("warnung", "Tagesgang",
             f"Über den Tag schwankt das Gewicht um {tg['amplitude_kg'] * 1000:.0f} g (Spitze–Spitze). Meist Temperatur "
             "(Sonne auf Flasche und Platte, Kriechen des Kunststoffs). Waage beschatten; mit einem Temperatursensor in den "
             "Einstellungen lässt sich der Einfluss beziffern. Achtung: Wird jeden Tag zur gleichen Zeit viel Gas verbraucht "
             "(z. B. abends kochen), sieht das ähnlich aus – an Tagen ohne Verbrauch prüfen.")
    temp = e.get("einfluss_temperatur")
    if temp and temp.get("steigung") is not None and abs(temp.get("r") or 0) > 0.5 and abs(temp["effekt_kg"]) > 0.05:
        tipp("warnung", "Temperatureinfluss",
             f"{temp['steigung'] * 1000:+.1f} g je °C (r = {temp['r']}), über {temp['spanne']} °C also {temp['effekt_kg'] * 1000:+.0f} g. "
             "Die Waage kann das ausgleichen: im Panel unter Analyse → Einflüsse „In die Waage übernehmen“. Die Temperatur "
             "schreibt die Integration beim Aufwachen selbst in die Waage (Sensor unter Einstellungen).")
    akku = e.get("einfluss_akku")
    if akku and akku.get("steigung") is not None and abs(akku.get("r") or 0) > 0.5 and abs(akku["effekt_kg"]) > 0.05:
        tipp("warnung", "Einfluss der Akkuspannung",
             f"Das Gewicht hängt mit der Akkuspannung zusammen ({akku['steigung'] * 1000:+.0f} g/V, r = {akku['r']}). "
             "Hinweis auf schwankende Versorgung des HX711 (AVDD).")

    if e.get("anzahl_anstiege", 0) >= 3:
        tipp("info", "Anstiege ohne Flaschenwechsel",
             f"{e['anzahl_anstiege']}× stieg das Gewicht bleibend um mehr als {ANSTIEG_KG * 1000:.0f} g. Gewollt (etwas abgestellt, Schnee, "
             "Regen auf der Platte)? Sonst auf Kriechen der Platte oder Drift achten.")

    kal = e.get("kalibrierung")
    if kal is None:
        tipp("info", "Kalibrierung prüfen",
             "Noch keine Referenzmessung. Ein bekanntes Gewicht (am besten 5–15 kg, z. B. gewogene Wasserkanister) auf die leere "
             "Waage stellen, Waage wach halten und im Panel „Referenz erfassen“ drücken. Mit zwei oder mehr Gewichten "
             "(auch 0 kg) berechnet das Panel Nullpunkt, Faktor und Linearität.")
    else:
        if kal.get("plausibel") is False:
            tipp("warnung", "Referenz unplausibel", kal["hinweis"])
        f24 = kal.get("fehler_bei_24kg")
        if f24 is not None and abs(f24) > 0.1:
            tipp("warnung", "Kalibrierung weicht ab",
                 f"Bei voller 11-kg-Flasche (ca. 24 kg) zeigt die Waage {f24 * 1000:+.0f} g falsch. Mit dem größten Referenzgewicht "
                 "neu kalibrieren (Knopf „Waage kalibrieren“) oder den Vorschlag im Reiter Kalibrierung übernehmen.")
        elif f24 is not None:
            tipp("ok", "Kalibrierung passt", f"Abweichung bei ca. 24 kg nur {f24 * 1000:+.0f} g.")
        lin = kal.get("linearitaet_kg")
        if lin is not None and lin > 0.1:
            tipp("warnung", "Nichtlinearität",
                 f"Die Referenzpunkte liegen bis zu {lin * 1000:.0f} g neben einer Geraden. Prüfen: Druckstücke liegen mittig auf den "
                 "Kugeln, keine Zelle stößt an (Fußdeckel), Platte liegt nirgends auf dem Unterbau auf.")

    aus = e.get("ausfaelle")
    if aus and aus.get("fehlende_meldungen", 0) > 3:
        tipp("info", "Fehlende Meldungen",
             f"{aus['fehlende_meldungen']} Messzyklen fehlen (Takt {aus['takt_min']} min, größte Lücke {aus['groesste_luecke_h']} h). "
             "WLAN-Empfang am Aufstellort prüfen (Sensor „WLAN Signal“) oder Akku.")
    reihen = {"warnung": 0, "info": 1, "ok": 2}
    tipps.sort(key=lambda t: reihen.get(t["stufe"], 9))
    return tipps


if __name__ == "__main__":       # Auswertung einer Protokolldatei auf der Kommandozeile
    import json
    import sys

    from .protokoll import lese_csv  # noqa: E402

    print(json.dumps(auswerten(lese_csv(sys.argv[1])), indent=1, ensure_ascii=False)[:20000])
