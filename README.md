# Tracker Enhanced

Enhanced GPS → Blender flight path generator with enrichment, markers, camera follow, and unified scripts.

- Full guide: see `docs/README.md`
- Architecture: `docs/ARCHITECTURE.md`
- Blender usage: `docs/BLENDER_GUIDE.md`
- Addon docs: `docs/ADDON.md`

Quick start:

```pwsh
# Create a venv and install deps
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt

# Generate enhanced outputs (example)
python generate_enhanced_flight.py --srt data/DJI_0010.SRT --mp4 data/DJI_knoll.MP4 --auto-base --markers --camera --csv

# Run tests
pytest -q
```

CLI (after install):

```pwsh
python -m build
pip install dist/tracker_enhanced-0.1.0-py3-none-any.whl
flightgen --help
```