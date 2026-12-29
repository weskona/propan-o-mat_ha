"""Konstanten der PROPAN-O-MAT-Integration."""

DOMAIN = "propan_o_mat"
VERSION = "1.1.0"

PANEL_URL = "propan-o-mat"
PANEL_ELEMENT = "propan-o-mat-panel"
STATIC_URL = "/propan_o_mat_static"

CONF_AUFBEWAHRUNG = "aufbewahrung_tage"
STANDARD_AUFBEWAHRUNG = 400

WACH_ENTITY = "input_boolean.gasflaschenwaage_wach"   # aus gasflaschenwaage_paket.yaml

# Rolle -> (Domäne, Entitätsname in der Firmware gasflaschenwaage.yaml)
ROLLEN = {
    "roh": ("sensor", "Waage Rohwert"),
    "brutto": ("sensor", "Gasflasche Gewicht brutto"),
    "rest": ("sensor", "Gas Restmenge"),
    "pct": ("sensor", "Gas Füllstand"),
    "verbrauch": ("sensor", "Gas Verbrauch"),
    "reichweite": ("sensor", "Gas Reichweite"),
    "akku_v": ("sensor", "Batterie Spannung"),
    "akku": ("sensor", "Batterie"),
    "usb": ("binary_sensor", "USB-Betrieb"),
    "wlan": ("sensor", "WLAN Signal"),
    "offset": ("number", "Kalibrierung Nullpunkt"),
    "faktor": ("number", "Kalibrierung Faktor"),
    "ein_korr": ("number", "Einschwingkorrektur"),
    "ein_tau": ("number", "Einschwingzeitkonstante"),
    "temp_k": ("number", "Temperaturkoeffizient"),
    "temp_ref": ("number", "Bezugstemperatur"),
    "t_wach": ("sensor", "Zeit seit Wecken"),
    "korrektur": ("sensor", "Korrektur"),
    "temp_fw": ("sensor", "Temperatur Ausgleich"),
    "temp_in": ("number", "Temperatur Aufstellort"),     # schreibt die Integration beim Aufwachen (Sensor aus dem Panel)
    "zuletzt": ("sensor", "Zuletzt gemeldet"),
    "online": ("binary_sensor", "Online"),
    "leer": ("number", "Flasche Leergewicht"),
    "fuell": ("number", "Flasche Füllmenge"),
    "kal_gewicht": ("number", "Kalibriergewicht"),
    "btn_nullen": ("button", "Waage nullen (ohne Flasche)"),
    "btn_kal": ("button", "Waage kalibrieren (Kalibriergewicht aufgelegt)"),
}

# Frühere Namen/Domänen (ältere Firmware) – werden weiter erkannt: Rolle -> (Domäne, Name)
ALT_NAMEN = {
    "akku_v": ("sensor", "Akku Spannung"),
    "akku": ("sensor", "Akku"),
    "offset": ("sensor", "Kalibrierung Nullpunkt"),
    "faktor": ("sensor", "Kalibrierung Faktor"),
}

# Korrekturen, die das Panel in die Waage schreiben darf (Rolle der number-Entität)
KORREKTUREN = ("offset", "faktor", "ein_korr", "ein_tau", "temp_k", "temp_ref")

# Werte, die in jeder Protokollzeile mitgeschrieben werden: Spalte -> Rolle
PROTOKOLL_WERTE = {"roh": "roh", "brutto": "brutto", "rest": "rest", "akku_v": "akku_v", "wlan": "wlan",
                   "t_wach": "t_wach", "korr": "korrektur"}
