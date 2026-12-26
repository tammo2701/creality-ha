# Creality Ender-5 S1 for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub Release](https://img.shields.io/github/v/release/tammo2701/creality-ender5s1)](https://github.com/tammo2701/creality-ender5s1/releases)
[![Validate](https://github.com/tammo2701/creality-ender5s1/actions/workflows/validate.yml/badge.svg)](https://github.com/tammo2701/creality-ender5s1/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🇩🇪 [Deutsche Version lesen (README.de.md)](README.de.md)

Local Home Assistant custom integration (`creality_ender5s1`) for the **Creality Ender-5 S1** 3D printer.  
No cloud account or extra Python packages required — it uses Home Assistant's built-in `aiohttp` client.

## Features

- **Print control buttons**
  - **Start Print** (resumes a paused print or starts the last/newest G-code file)
  - **Pause Print**
  - **Stop Print**
- **Sensors**
  - **Print status** (`idle`, `printing`, `paused`, `complete`, `error`)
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
  - Update camera URLs, API key, and polling interval anytime without re-adding the integration

## Supported Connection Types

Because the Ender-5 S1 does not include built-in Wi-Fi, this integration supports the two most common local connections:

1. **Moonraker / Klipper** (default port `7125`)  
   e.g. Creality Sonic Pad, Nebula Pad, or a Raspberry Pi running Klipper / Mainsail / Fluidd.
2. **Creality Wi-Fi Box (WebSocket)** (default port `9999`)  
   Direct local WebSocket connection.

## Installation

### Option 1: HACS (recommended)

1. Open **HACS** in Home Assistant.
2. Open the menu (top right) → **Custom repositories**.
3. Add the URL of this repository and select **Integration** as the category.
4. Search for **Creality Ender-5 S1** and click **Download**.
5. Restart Home Assistant.

### Option 2: Manual installation

1. Copy the `custom_components/creality_ender5s1` folder into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Creality Ender-5 S1**.
3. Enter:
   - **Connection type** (Moonraker/Klipper or Creality Wi-Fi Box)
   - **IP address or hostname**
   - **Port** (`7125` for Moonraker, `9999` for Creality WS)
   - Optional: **API key** (only if Moonraker authentication is enabled)
   - Optional: **Camera stream URL** and **Camera snapshot URL**
   - Optional: **Polling interval** (seconds, default `10`)

You can adjust camera URLs, API key, and polling interval later via **Settings → Devices & Services → Creality Ender-5 S1 → Configure**.

## Lovelace Dashboard Example

Add a **Manual** card on your dashboard (adjust entity IDs if you chose a custom printer name):

```yaml
type: vertical-stack
cards:
  - type: picture-entity
    entity: camera.creality_ender_5_s1_kamera
    camera_view: live
    show_state: false
    show_name: true
    name: Ender-5 S1 Live Camera

  - type: entities
    title: Print Status & Time Remaining
    entities:
      - entity: sensor.creality_ender_5_s1_druckstatus
        name: Status
      - entity: sensor.creality_ender_5_s1_restzeit_hh_mm_ss
        name: Time Remaining
      - entity: sensor.creality_ender_5_s1_geschatztes_ende
        name: ETA
      - entity: sensor.creality_ender_5_s1_fortschritt
        name: Progress
      - entity: sensor.creality_ender_5_s1_aktuelle_datei
        name: File
      - entity: sensor.creality_ender_5_s1_dusentemperatur
        name: Nozzle
      - entity: sensor.creality_ender_5_s1_betttemperatur
        name: Bed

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

## Common Camera URLs

- **Creality Sonic Pad / MJPG-Streamer:**
  - Stream: `http://<IP>:8080/?action=stream`
  - Snapshot: `http://<IP>:8080/?action=snapshot`
- **Mainsail / Fluidd (nginx proxy):**
  - Stream: `http://<IP>/webcam/?action=stream`
  - Snapshot: `http://<IP>/webcam/?action=snapshot`

## License

This project is licensed under the [MIT License](LICENSE).