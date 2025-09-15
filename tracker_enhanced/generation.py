"""Shared generation utilities for creating enriched Blender flight scripts.

This consolidates logic so CLI, batch tools, and Blender add-on all call
the same code path, reducing drift.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .core import SRTParser, MP4MetadataExtractor, CoordinateConverter
from .phase1_enrich import compute_enriched_metrics, export_metadata, generate_enriched_blender_script
from .phase2_visuals import generate_waypoint_marker_script
from .phase4_integration import generate_camera_follow_script, export_csv


def generate_flight(
    srt: str,
    mp4: str | None = None,
    scale: float = 1000.0,
    markers: bool = False,
    camera: bool = False,
    csv: bool = False,
    unified_only: bool = False,
    base_output: str | None = None,
) -> Dict[str, Any]:
    """Generate enriched flight artifacts.

    Returns dict with keys: base_script, meta_json, marker_script?, camera_script?, csv_file?, unified_script?
    """
    srt_path = Path(srt)
    base_stem = Path(base_output).stem if base_output else (srt_path.stem + "_enhanced")
    parser = SRTParser(str(srt_path))
    gps_points = parser.parse()
    if not gps_points:
        raise ValueError("No GPS points parsed from SRT")

    frame_rate = 24.0
    if mp4:
        fr = MP4MetadataExtractor(mp4).get_frame_rate()
        frame_rate = fr or frame_rate

    converter = CoordinateConverter(gps_points, scale)
    bcoords = converter.to_blender_coordinates()
    meta = compute_enriched_metrics(bcoords)

    base_script = f"{base_stem}.py"
    generate_enriched_blender_script(bcoords, meta, base_script, frame_rate)
    meta_json = export_metadata(meta, base_script)

    marker_script = None
    camera_script = None
    csv_file = None

    if markers and not unified_only:
        marker_script = f"{base_stem}_markers.py"
        generate_waypoint_marker_script(bcoords, marker_script)

    if (unified_only and camera) or (camera and not unified_only):
        camera_script = f"{base_stem}_camera.py"
        generate_camera_follow_script(bcoords, camera_script)

    if csv:
        csv_file = f"{base_stem}.csv"
        export_csv(bcoords, csv_file)

    unified_script = None
    if markers or camera or unified_only:
        # Always create unified script when both features, or unified_only set
        if (markers and camera) or unified_only:
            unified_script = f"{base_stem}_all.py"
            # Build sections
            base_code = Path(base_script).read_text(encoding='utf-8', errors='ignore')
            marker_code = ""
            camera_code = ""
            if marker_script and Path(marker_script).exists():
                marker_code = Path(marker_script).read_text(encoding='utf-8', errors='ignore')
            elif unified_only and markers:
                marker_code = "# (Markers inline generation placeholder)\n"
            if camera_script and Path(camera_script).exists():
                camera_code = Path(camera_script).read_text(encoding='utf-8', errors='ignore')
            elif unified_only and camera:
                camera_code = "# (Camera inline generation placeholder)\n"
            banner = (
                f"# Unified script generated from {srt_path.name}\n"
                f"# Frame rate: {frame_rate}\n"
                f"# Scale: {scale}\n\n"
            )
            Path(unified_script).write_text(
                banner + base_code + "\n\n# ==== MARKERS SECTION ====\n\n" + marker_code + "\n\n# ==== CAMERA SECTION ====\n\n" + camera_code,
                encoding='utf-8'
            )

    return {
        'base_script': base_script,
        'meta_json': str(meta_json),
        'marker_script': marker_script,
        'camera_script': camera_script,
        'csv_file': csv_file,
        'unified_script': unified_script,
        'frame_rate': frame_rate,
        'points': len(gps_points),
    }
