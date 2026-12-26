# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-12-26

### Added
- Initial release of the **Creality Ender-5 S1** Home Assistant custom integration (`creality_ender5s1`).
- Support for **Moonraker / Klipper** (default port `7125`) and **Creality Wi-Fi Box WebSocket** (default port `9999`).
- Print control buttons: **Start Print**, **Pause Print**, **Stop Print**.
- Sensors: Print status, Remaining time (duration), Remaining time (`HH:MM:SS`), ETA, Progress (`%`), Current file, Nozzle temperature, Bed temperature.
- Live camera entity supporting **MJPEG streams**, **JPEG snapshots**, and **RTSP/RTMP streams**.
- UI config flow and options flow with English and German translations.
- HACS metadata (`hacs.json`) and GitHub Actions validation workflow (`hassfest` & HACS).