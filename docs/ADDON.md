# Blender Add-on (MVP)

## Features
- Generate enriched flight path from SRT (+ optional MP4)
- Options: markers, camera, unified script, CSV export
- Inline object creation (no script execution needed)
- Custom output directory for artifacts
- Preview metrics (duration, altitude range)
- Lightweight log area

## Installation
1. Build a zip:
   - Create a folder `gps_flight_addon` containing:
     - `tracker_enhanced/` package (at least `core.py`, `generation.py`, `phase1_enrich.py`, `phase2_visuals.py`, `phase4_integration.py`, `phase5_addon/`)
     - `VERSION`
   - Zip that folder: `gps_flight_addon.zip` (the zip root must expose `tracker_enhanced/` directly for imports).
2. In Blender: Edit > Preferences > Add-ons > Install... > select the zip.
3. Enable: "GPS Flight Tracker (Enhanced)".
4. Open 3D View > Sidebar (N) > "GPS Flight" tab.

## Usage
1. Select SRT path (and MP4 path if available).
2. Adjust scale if needed.
3. Toggle options (Unified Only recommended for single script use / inline objects for direct creation).
4. Click "Generate Flight".
5. View objects: `FlightPath` empty, `FlightPathVisualization` mesh.

## Output Artifacts
- `<base>_enhanced.py` (always)
- `<base>_enhanced_meta.json`
- `<base>_enhanced_all.py` (if unified or both features)
- `<base>_enhanced.csv` (if CSV enabled)

## Inline Object Mode
When enabled, the add-on directly builds the flight path objects and animation in the current scene, bypassing the need to run scripts manually.

## Preview Metrics
Updated after generation:
- Duration (seconds)
- Altitude min/max (scaled)

## Log Panel
Shows the last few generation actions (rolling buffer, truncated to ~4000 chars).

## Uninstall
- Disable or remove from Blender Add-ons preferences.
- Delete generated artifacts manually if no longer needed.

## Future Enhancements
- Live preview before keyframe commit
- Geometry Nodes driven altitude gradient
- Error panel with expand/copy
- Batched multi-SRT import in one scene

---
MVP complete.
