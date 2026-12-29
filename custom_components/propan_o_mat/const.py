"""Konstanten der PROPAN-O-MAT-Integration."""

DOMAIN = "propan_o_mat"
VERSION = "1.0.0"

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
    "offset": ("sensor", "Kalibrierung Nullpunkt"),
    "faktor": ("sensor", "Kalibrierung Faktor"),
    "zuletzt": ("sensor", "Zuletzt gemeldet"),
    "online": ("binary_sensor", "Online"),
    "leer": ("number", "Flasche Leergewicht"),
    "fuell": ("number", "Flasche Füllmenge"),
    "kal_gewicht": ("number", "Kalibriergewicht"),
    "btn_nullen": ("button", "Waage nullen (ohne Flasche)"),
    "btn_kal": ("button", "Waage kalibrieren (Kalibriergewicht aufgelegt)"),
}

# Frühere Namen (Firmware bis Ende 2026) – werden weiter erkannt
ALT_NAMEN = {"akku_v": "Akku Spannung", "akku": "Akku"}

# Werte, die in jeder Protokollzeile mitgeschrieben werden: Spalte -> Rolle
PROTOKOLL_WERTE = {"roh": "roh", "brutto": "brutto", "rest": "rest", "akku_v": "akku_v", "wlan": "wlan"}
