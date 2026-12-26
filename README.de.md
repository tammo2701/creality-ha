# Creality 3D Printer für Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub Release](https://img.shields.io/github/v/release/tammo2701/creality-ender5s1)](https://github.com/tammo2701/creality-ender5s1/releases)
[![Validate](https://github.com/tammo2701/creality-ender5s1/actions/workflows/validate.yml/badge.svg)](https://github.com/tammo2701/creality-ender5s1/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🇬🇧 [Read the English version (README.md)](README.md)

Lokale Home Assistant Integration (`creality_printer`) für **Creality 3D-Drucker** – z. B. **Ender-5 S1**, **Ender-3 V3 Serie**, **K1 / K1 Max / K1C** sowie alle Drucker mit **Moonraker/Klipper** (Sonic Pad, Nebula Pad) oder **Creality WebSocket (Port 9999)**.

Keine Cloud und keine zusätzlichen Python-Pakete nötig – nutzt direkt das in Home Assistant eingebaute `aiohttp`.

## Funktionen

- **Buttons zur Steuerung**
  - **Druck starten** (setzt einen pausierten Druck fort oder startet die letzte/neueste G-Code-Datei)
  - **Druck pausieren**
  - **Druck stoppen**
- **Sensoren**
  - **Druckstatus** (`idle`, `printing`, `paused`, `complete`, `error`)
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
  - Name und Modell frei wählbar (z. B. `Ender-5 S1`, `K1 Max`)
  - Kamera-URLs, API-Key und Abfrageintervall jederzeit nachträglich änderbar

## Unterstützte Verbindungsarten

1. **Moonraker / Klipper** (Standard-Port `7125`)  
   z. B. Creality Sonic Pad, Nebula Pad, K1-Serie oder Raspberry Pi mit Klipper / Mainsail / Fluidd.
2. **Creality Wi-Fi Box / Creality WebSocket** (Standard-Port `9999`)  
   Direkte lokale WebSocket-Verbindung.

## Installation

### Option 1: HACS (empfohlen)

1. Öffne **HACS** in Home Assistant.
2. Klicke oben rechts auf das Menü → **Benutzerdefinierte Repositories**.
3. Füge die URL dieses Repositories (`https://github.com/tammo2701/creality-ender5s1`) hinzu und wähle als Kategorie **Integration**.
4. Suche nach **Creality 3D Printer** und klicke auf **Herunterladen**.
5. Starte Home Assistant neu.

### Option 2: Manuelle Installation

1. Kopiere den Ordner `custom_components/creality_printer` in das `config/custom_components/`-Verzeichnis deiner Home Assistant Installation.
2. Starte Home Assistant neu.

## Einrichtung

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