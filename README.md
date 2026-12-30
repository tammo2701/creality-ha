# Creality 3D Printer for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub Release](https://img.shields.io/github/v/release/tammo2701/creality-ha)](https://github.com/tammo2701/creality-ha/releases)
[![Validate](https://github.com/tammo2701/creality-ha/actions/workflows/validate.yml/badge.svg)](https://github.com/tammo2701/creality-ha/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Creality 3D Printer Logo](custom_components/creality_printer/brand/logo.png)

> 🇩🇪 [Deutsche Version lesen (README.de.md)](README.de.md)

Universal local Home Assistant integration (`creality_printer`) for **all Creality 3D printers** — including the **K1 / K1C / K1 Max**, **K2 series**, **Ender series**, **CR series**, and any printer connected via **Moonraker/Klipper** (e.g. Sonic Pad, Nebula Pad) or **Creality WebSocket (port 9999)**.

No cloud account or extra Python packages required — it uses Home Assistant's built-in `aiohttp` client.

## Features

- **Automatic local discovery**
  - Detects compatible Creality / Moonraker printers automatically on your local network via **mDNS / Zeroconf** and **DHCP** and offers them directly in Home Assistant for one-click setup
  - Automatically probes Moonraker (`7125`) and Creality WebSocket (`9999`)
- **Print control buttons**
  - **Start Print** (resumes a paused print or starts the last/newest G-code file)
  - **Pause Print**
  - **Stop Print**
- **Sensors**
  - **Print status** (`idle`, `printing`, `paused`, `complete`, `error`); common printer values such as `running` are normalized to `printing`
  - **Running** binary sensor (`on` while printing, `off` otherwise; paused counts as not running), suitable for automations
  - **Remaining time** (duration in seconds/minutes with formatted attributes)
  - **Remaining time (HH:MM:SS)** (ready-to-display text, e.g. `01:24:30`)
  - **Estimated finish (ETA)** (timestamp)
  - **Progress** (`%`)
  - **Current file**
  - **Nozzle temperature** (`°C`, with target temperature attribute)
  - **Bed temperature** (`°C`, with target temperature attribute)
- **Live camera**
  - Supports **MJPEG streams**, **JPEG snapshots**, and **RTSP/RTMP streams**
  - Defaults to `http://<IP>:8080/?action=stream` and `http://<IP>:8080/?action=snapshot` if no URLs are configured (common for Sonic Pad / MJPG-Streamer)
- **UI configuration & options flow**
  - Full setup wizard in English and German
  - Configurable printer name and model
  - Update camera URLs, API key, and polling interval anytime without re-adding the integration

## Supported Connection Types

1. **Moonraker / Klipper** (default port `7125`)  
   e.g. Creality Sonic Pad, Nebula Pad, K1/K2 series, or any Klipper / Mainsail / Fluidd setup.
2. **Creality Wi-Fi / WebSocket** (default port `9999`)  
   Direct local WebSocket connection supported by many Creality printers and Wi-Fi boxes.

## Installation

### Option 1: HACS (recommended)

1. Open **HACS** in Home Assistant.
2. Search for **Creality 3D Printer** (or add `https://github.com/tammo2701/creality-ha` under **Custom repositories** with category **Integration**).
3. Click **Download**.
4. Restart Home Assistant.

### Option 2: Manual installation

1. Copy the `custom_components/creality_printer` folder into your Home Assistant `config/custom_components/` directory (or extract the release ZIP into `config/`).
2. Restart Home Assistant.

## Configuration

### Automatic discovery (recommended)

After restarting Home Assistant, compatible printers on your local network appear automatically under **Settings → Devices & Services → Discovered**. Click **Configure**, review the name/model and camera settings, and confirm.

### Manual setup

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Creality 3D Printer**.
3. Enter:
   - **Name** and optional **Model** (e.g. `K1 Max`, `Ender-3 V3`)
   - **Connection type** (Moonraker/Klipper or Creality WebSocket)
   - **IP address or hostname**
   - **Port** (`7125` for Moonraker, `9999` for Creality WS)
   - Optional: **API key** (only if Moonraker authentication is enabled)
   - Optional: **Camera stream URL** and **Camera snapshot URL**
   - Optional: **Polling interval** (seconds, default `10`)

You can adjust camera URLs, API key, and polling interval later via **Settings → Devices & Services → Creality 3D Printer → Configure**.

## Lovelace Dashboard Example

Add a **Manual** card on your dashboard (adjust entity IDs if you chose a custom printer name):

```yaml
type: vertical-stack
cards:
  - type: picture-entity
    entity: camera.creality_3d_printer_kamera
    camera_view: live
    show_state: false
    show_name: true
    name: Creality Live Camera

  - type: entities
    title: Print Status & Time Remaining
    entities:
      - entity: sensor.creality_3d_printer_druckstatus
        name: Status
      - entity: sensor.creality_3d_printer_restzeit_hh_mm_ss
        name: Time Remaining
      - entity: sensor.creality_3d_printer_geschatztes_ende
        name: ETA
      - entity: sensor.creality_3d_printer_fortschritt
        name: Progress
      - entity: sensor.creality_3d_printer_aktuelle_datei
        name: File
      - entity: sensor.creality_3d_printer_dusentemperatur
        name: Nozzle
      - entity: sensor.creality_3d_printer_betttemperatur
        name: Bed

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

## Common Camera URLs

- **Creality Sonic Pad / MJPG-Streamer:**
  - Stream: `http://<IP>:8080/?action=stream`
  - Snapshot: `http://<IP>:8080/?action=snapshot`
- **Mainsail / Fluidd (nginx proxy):**
  - Stream: `http://<IP>/webcam/?action=stream`
  - Snapshot: `http://<IP>/webcam/?action=snapshot`

## License

This project is licensed under the [MIT License](LICENSE).