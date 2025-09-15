from __future__ import annotations
import argparse
from pathlib import Path
from .core import SRTParser, MP4MetadataExtractor, CoordinateConverter
from .phase1_enrich import compute_enriched_metrics, export_metadata, generate_enriched_blender_script
from .phase2_visuals import generate_waypoint_marker_script
from .phase4_integration import generate_camera_follow_script, export_csv


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Unified CLI for enhanced GPS → Blender pipeline")
    p.add_argument("--srt", required=True, help="Input SRT file")
    p.add_argument("--mp4", help="Optional MP4 for frame rate detection")
    p.add_argument("--scale", type=float, default=1000.0)
    p.add_argument("--base", help="Base output stem (default: <srt>_enhanced)")
    p.add_argument("--markers", action="store_true")
    p.add_argument("--camera", action="store_true")
    p.add_argument("--csv", action="store_true")
    p.add_argument("--unified", action="store_true", help="Emit single *_all.py script (includes markers & camera)")
    return p

def main():  # pragma: no cover
    ap = build_parser()
    args = ap.parse_args()
    base_stem = args.base or (Path(args.srt).stem + "_enhanced")

    parser = SRTParser(args.srt)
    gps_pts = parser.parse()
    if not gps_pts:
        print("No GPS points parsed.")
        return 1
    frame_rate = 24.0
    if args.mp4:
        fr = MP4MetadataExtractor(args.mp4).get_frame_rate()
        frame_rate = fr or frame_rate

    converter = CoordinateConverter(gps_pts, args.scale)
    bcoords = converter.to_blender_coordinates()
    meta = compute_enriched_metrics(bcoords)

    base_script = f"{base_stem}.py"
    generate_enriched_blender_script(bcoords, meta, base_script, frame_rate)
    export_metadata(meta, base_script)

    marker_script = None
    cam_script = None

    if args.markers or args.unified:
        marker_script = f"{base_stem}_markers.py"
        generate_waypoint_marker_script(bcoords, marker_script)

    if args.camera or args.unified:
        cam_script = f"{base_stem}_camera.py"
        generate_camera_follow_script(bcoords, cam_script)

    if args.csv:
        export_csv(bcoords, f"{base_stem}.csv")

    if args.unified:
        unified = f"{base_stem}_all.py"
        parts = []
        parts.append(Path(base_script).read_text(encoding='utf-8', errors='ignore'))
        if marker_script and Path(marker_script).exists():
            parts.append("# ==== MARKERS SECTION ====\n" + Path(marker_script).read_text(encoding='utf-8', errors='ignore'))
        if cam_script and Path(cam_script).exists():
            parts.append("# ==== CAMERA SECTION ====\n" + Path(cam_script).read_text(encoding='utf-8', errors='ignore'))
        banner = (
            f"# Unified script generated from {args.srt}\n" \
            f"# Frame rate: {frame_rate}\n" \
            f"# Scale: {args.scale}\n\n"
        )
        Path(unified).write_text(banner + "\n\n".join(parts), encoding='utf-8')
        print(f"Unified script: {unified}")

    print("Done.")
    return 0

if __name__ == '__main__':  # pragma: no cover
    raise SystemExit(main())
