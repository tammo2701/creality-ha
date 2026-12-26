# Creality Ender-5 S1 für Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub Release](https://img.shields.io/github/v/release/tammo2701/creality-ender5s1)](https://github.com/tammo2701/creality-ender5s1/releases)
[![Validate](https://github.com/tammo2701/creality-ender5s1/actions/workflows/validate.yml/badge.svg)](https://github.com/tammo2701/creality-ender5s1/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🇬🇧 [Read the English version (README.md)](README.md)

Lokale Home Assistant Integration (`creality_ender5s1`) für deinen **Creality Ender-5 S1** 3D-Drucker.  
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
  - Kamera-URLs, API-Key und Abfrageintervall jederzeit nachträglich änderbar

## Unterstützte Verbindungsarten

Da der Ender-5 S1 von Werk aus kein WLAN besitzt, unterstützt die Integration die zwei gängigsten Anbindungen:

1. **Moonraker / Klipper** (Standard-Port `7125`)  
   z. B. Creality Sonic Pad, Nebula Pad oder Raspberry Pi mit Klipper / Mainsail / Fluidd.
2. **Creality Wi-Fi Box (WebSocket)** (Standard-Port `9999`)  
   Direkte lokale WebSocket-Verbindung.

## Installation

### Option 1: HACS (empfohlen)

1. Öffne **HACS** in Home Assistant.
2. Klicke oben rechts auf das Menü → **Benutzerdefinierte Repositories**.
3. Füge die URL dieses Repositories hinzu und wähle als Kategorie **Integration**.
4. Suche nach **Creality Ender-5 S1** und klicke auf **Herunterladen**.
5. Starte Home Assistant neu.

### Option 2: Manuelle Installation

1. Kopiere den Ordner `custom_components/creality_ender5s1` in das `config/custom_components/`-Verzeichnis deiner Home Assistant Installation.
2. Starte Home Assistant neu.

## Einrichtung

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen** und suche nach **Creality Ender-5 S1**.
2. Gib Verbindungsart, IP-Adresse, Port und optional deinen API-Key sowie die Kamera-URLs ein.
3. Du kannst die Kamera-URLs und das Abfrageintervall jederzeit nachträglich über **Einstellungen → Geräte & Dienste → Creality Ender-5 S1 → Konfigurieren** ändern.

## Dashboard-Beispiel (Lovelace)

Füge diese Karte über **Dashboard bearbeiten → Karte hinzufügen → Manuell** ein (Entity-IDs ggf. an deinen gewählten Namen anpassen):

```yaml
type: vertical-stack
cards:
  - type: picture-entity
    entity: camera.creality_ender_5_s1_kamera
    camera_view: live
    show_state: false
    show_name: true
    name: Ender-5 S1 Live-Kamera

  - type: entities
    title: Druckstatus & Restzeit
    entities:
      - entity: sensor.creality_ender_5_s1_druckstatus
        name: Status
      - entity: sensor.creality_ender_5_s1_restzeit_hh_mm_ss
        name: Verbleibende Zeit
      - entity: sensor.creality_ender_5_s1_geschatztes_ende
        name: Fertig um
      - entity: sensor.creality_ender_5_s1_fortschritt
        name: Fortschritt
      - entity: sensor.creality_ender_5_s1_aktuelle_datei
        name: Datei
      - entity: sensor.creality_ender_5_s1_dusentemperatur
        name: Düse
      - entity: sensor.creality_ender_5_s1_betttemperatur
        name: Druckbett

  - type: horizontal-stack
    cards:
      - type: button
        entity: button.creality_ender_5_s1_druck_starten
        name: Start
        icon: mdi:play
      - type: button
        entity: button.creality_ender_5_s1_druck_pausieren
        name: Pause
        icon: mdi:pause
      - type: button
        entity: button.creality_ender_5_s1_druck_stoppen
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