# Changelog

All notable changes to this project will be documented in this file.

## [1.2.0] - 2026-12-30

### Added
- Running binary sensor for automation use.

### Changed
- Normalize printer status values such as `running` to `printing` and expose a fixed set of status options.

## [1.1.0] - 2026-12-27

### Added
- Automatic local network discovery via **mDNS / Zeroconf** and **DHCP** (`async_step_zeroconf`, `async_step_dhcp`, and `async_step_confirm`) with automatic Moonraker/Creality WebSocket probing.
- New universal brand assets (`icon.png`, `dark_icon.png`, `logo.png`, `dark_logo.png`).

### Changed
- Removed all remaining model-specific references so the integration is fully universal for all Creality 3D printers (`Creality 3D Printer`).
- Updated English and German translations and documentation for automatic discovery and v1.1.0.

## [1.0.0] - 2026-12-26

### Added
- Initial release of the **Creality 3D Printer** Home Assistant custom integration (`creality_printer`) supporting Moonraker/Klipper and Creality WebSocket printers.
- Print control buttons: Start / Resume, Pause, and Stop.
- Sensors for print status, remaining time (duration & `HH:MM:SS`), ETA, progress, current file, nozzle temperature, and bed temperature.
- Live camera entity supporting MJPEG streams, JPEG snapshots, and RTSP/RTMP streams.
- UI config flow and options flow with English and German translations.