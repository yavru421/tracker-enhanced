# Architecture Overview

## Pipeline Summary
```
SRT (.SRT) + optional MP4 (.MP4)
   │
   ├─> tracker_enhanced.core.SRTParser → raw GPS points
   ├─> tracker_enhanced.core.MP4MetadataExtractor → frame rate (optional)
   │
   ├─> CoordinateConverter → Blender-space coordinates
   │
   ├─> Phase 1 (phase1_enrich) → metrics, metadata JSON
   ├─> Phase 2 (phase2_visuals) → waypoint marker script
   ├─> Phase 4 (phase4_integration) → camera follow + CSV export
   └─> (Future) Phase 6 advanced features
```

## Entry Points
- `drag_drop_enhanced.bat`: Batch multi-file enhanced generation (auto naming, markers, camera, CSV).
- `generate_enhanced_flight.py`: Programmatic CLI for single flight generation.
- `gps_to_blender.py`: Legacy/simple generator (baseline script).
- `validate_blender_scene.py`: In-Blender validation checks.
- `final_validation.py`: Orchestrated test & artifact validation.

## Key Modules
| Module | Responsibility | Outputs |
|--------|----------------|---------|
| core.py | Parse SRT + MP4, coordinate conversion | gps_points list |
| phase1_enrich.py | Compute speeds, metadata, produce enriched base script | *_enhanced.py, *_enhanced_meta.json |
| phase2_visuals.py | Generate waypoint marker script | *_enhanced_markers.py |
| phase4_integration.py | Camera follow + CSV export | *_enhanced_camera.py, *_enhanced.csv |
| phase6_advanced.py | Reserved for experimental features | (future) |

## Generated Artifacts (per flight)
| Artifact | Purpose |
|----------|---------|
| <base>_enhanced.py | Core Blender path + materials |
| <base>_enhanced_meta.json | Speeds, metrics, indices |
| <base>_enhanced_markers.py | Waypoint label objects |
| <base>_enhanced_camera.py | Camera following path |
| <base>_enhanced.csv | Coordinate/time table |

## Versioning
- `VERSION` file stores canonical version.
- `tracker_enhanced.__version__` exposes it programmatically.

## Future Improvements
1. Merge markers + camera into a single parameterized script.
2. Add logging (structured) replacing prints.
3. Provide Python package install + console script entry point.
4. Add CI for tests (mocking bpy).
5. Add geospatial reprojection support.
6. Implement caching for repeated SRT parses.

## Dependency Pinning
Pinned minimal runtime deps in `requirements.txt` for reproducibility.

## Blender Assumptions
- Blender is available at a fixed path for automated validation. Consider environment variable `BLENDER_EXE` fallback.

## Safety / Determinism
- All generation is pure function of SRT + optional MP4 + scale.
- No network calls in core pipeline (unless map generation used).

---
This document complements `PYTHON_FILES_OVERVIEW.md` for quick onboarding and maintenance.
