# Creality 3D Printer für Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub Release](https://img.shields.io/github/v/release/tammo2701/creality-ha)](https://github.com/tammo2701/creality-ha/releases)
[![Validate](https://github.com/tammo2701/creality-ha/actions/workflows/validate.yml/badge.svg)](https://github.com/tammo2701/creality-ha/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Creality 3D Printer Logo](custom_components/creality_printer/brand/logo.png)

> 🇬🇧 [Read the English version (README.md)](README.md)

Universelle lokale Home Assistant Integration (`creality_printer`) für **alle Creality 3D-Drucker** – z. B. **K1 / K1C / K1 Max**, **K2-Serie**, **Ender-Serie**, **CR-Serie** sowie alle Drucker mit **Moonraker/Klipper** (Sonic Pad, Nebula Pad) oder **Creality WebSocket (Port 9999)**.

Keine Cloud und keine zusätzlichen Python-Pakete nötig – nutzt direkt das in Home Assistant eingebaute `aiohttp`.

## Funktionen

- **Automatische lokale Geräteerkennung**
  - Erkennt kompatible Creality- und Moonraker-Drucker automatisch im lokalen Netzwerk per **mDNS / Zeroconf** und **DHCP** und bietet sie direkt in Home Assistant zur Einrichtung an
  - Prüft automatisch Moonraker (`7125`) und Creality WebSocket (`9999`)
- **Buttons zur Steuerung**
  - **Druck starten** (setzt einen pausierten Druck fort oder startet die letzte/neueste G-Code-Datei)
  - **Druck pausieren**
  - **Druck stoppen**
- **Sensoren**
  - **Druckstatus** (`idle`, `printing`, `paused`, `complete`, `error`); übliche Gerätewerte wie `running` werden zu `printing` vereinheitlicht
  - **Läuft** (binärer Sensor: `on` während des Druckens, sonst `off`; pausiert gilt als nicht laufend), geeignet für Automationen
  - **Verbleibende Zeit** (Dauer in Minuten/Sekunden, mit formatierten Attributen)
  - **Restzeit (HH:MM:SS)** (direkt lesbarer Text, z. B. `01:24:30`)
  - **Geschätztes Ende** (Zeitstempel / ETA)
  - **Fortschritt** (`%`)
  - **Aktuelle Datei**
  - **Düsentemperatur** (`°C`, inkl. Zieltemperatur als Attribut)
  - **Betttemperatur** (`°C`, inkl. Zieltemperatur als Attribut)
- **Live-Kamera**
  - Unterstützt **MJPEG-Streams**, **JPEG-Snapshots** und **RTSP/RTMP-Streams**
  - Wenn keine URLs angegeben werden, wird automatisch `http://<IP>:8080/?action=stream` bzw. `?action=snapshot` genutzt (Standard bei Sonic Pad / MJPG-Streamer).
- **Einrichtung & Optionen über die UI**
  - Einrichtungsassistent auf Deutsch und Englisch
  - Name und Modell frei wählbar (z. B. `K1 Max`, `Ender-3 V3`)
  - Kamera-URLs, API-Key und Abfrageintervall jederzeit nachträglich änderbar

## Unterstützte Verbindungsarten

1. **Moonraker / Klipper** (Standard-Port `7125`)  
   z. B. Creality Sonic Pad, Nebula Pad, K1-/K2-Serie oder Raspberry Pi mit Klipper / Mainsail / Fluidd.
2. **Creality Wi-Fi / WebSocket** (Standard-Port `9999`)  
   Direkte lokale WebSocket-Verbindung.

## Installation

### Option 1: HACS (empfohlen)

1. Öffne **HACS** in Home Assistant.
2. Suche nach **Creality 3D Printer** (oder füge `https://github.com/tammo2701/creality-ha` unter **Benutzerdefinierte Repositories** mit Kategorie **Integration** hinzu).
3. Klicke auf **Herunterladen**.
4. Starte Home Assistant neu.

### Option 2: Manuelle Installation

1. Kopiere den Ordner `custom_components/creality_printer` in das `config/custom_components/`-Verzeichnis deiner Home Assistant Installation (oder entpacke die Release-ZIP direkt in `config/`).
2. Starte Home Assistant neu.

## Einrichtung

### Automatische Erkennung (empfohlen)

Nach dem Neustart von Home Assistant erscheinen kompatible Drucker im lokalen Netzwerk automatisch unter **Einstellungen → Geräte & Dienste → Entdeckt**. Klicke auf **Konfigurieren**, prüfe Name/Modell sowie Kamera-URLs und bestätige die Einrichtung.

### Manuelle Einrichtung

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen** und suche nach **Creality 3D Printer**.
2. Gib Name, optional Modell, Verbindungsart, IP-Adresse, Port und optional API-Key sowie Kamera-URLs ein.
3. Du kannst die Kamera-URLs und das Abfrageintervall jederzeit nachträglich über **Einstellungen → Geräte & Dienste → Creality 3D Printer → Konfigurieren** ändern.

## Dashboard-Beispiel (Lovelace)

Füge diese Karte über **Dashboard bearbeiten → Karte hinzufügen → Manuell** ein (Entity-IDs ggf. an deinen gewählten Namen anpassen):

```yaml
type: vertical-stack
cards:
  - type: picture-entity
    entity: camera.creality_3d_printer_kamera
    camera_view: live
    show_state: false
    show_name: true
    name: Creality Live-Kamera

  - type: entities
    title: Druckstatus & Restzeit
    entities:
      - entity: sensor.creality_3d_printer_druckstatus
        name: Status
      - entity: sensor.creality_3d_printer_restzeit_hh_mm_ss
        name: Verbleibende Zeit
      - entity: sensor.creality_3d_printer_geschatztes_ende
        name: Fertig um
      - entity: sensor.creality_3d_printer_fortschritt
        name: Fortschritt
      - entity: sensor.creality_3d_printer_aktuelle_datei
        name: Datei
      - entity: sensor.creality_3d_printer_dusentemperatur
        name: Düse
      - entity: sensor.creality_3d_printer_betttemperatur
        name: Druckbett

  - type: horizontal-stack
    cards:
      - type: button
        entity: button.creality_3d_printer_druck_starten
        name: Start
        icon: mdi:play
      - type: button
        entity: button.creality_3d_printer_druck_pausieren
        name: Pause
        icon: mdi:pause
      - type: button
        entity: button.creality_3d_printer_druck_stoppen
        name: Stop
        icon: mdi:stop
```

## Hinweise zur Kamera

- Typische URLs beim **Creality Sonic Pad / MJPG-Streamer**:
  - Stream: `http://<IP>:8080/?action=stream`
  - Snapshot: `http://<IP>:8080/?action=snapshot`
- Typische URLs bei **Mainsail / Fluidd (nginx Proxy)**:
  - Stream: `http://<IP>/webcam/?action=stream`
  - Snapshot: `http://<IP>/webcam/?action=snapshot`

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE).