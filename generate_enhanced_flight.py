"""Driver script to execute Phase 1 & 2 functionality without modifying originals.

Usage (example):
    python generate_enhanced_flight.py --srt DJI_0010.SRT --mp4 DJI_0010.MP4 \
        --output flight_animation_enhanced.py --scale 1000

This will produce:
  - flight_animation_enhanced.py (enriched Blender script)
  - flight_animation_enhanced_meta.json (metadata)
  - flight_animation_enhanced_markers.py (Phase 2 marker augmentation)
  - OPTIONAL future artifacts (camera script / csv) if flags used
"""
from __future__ import annotations

import argparse
from pathlib import Path

from tracker_enhanced.generation import generate_flight


def main():
    ap = argparse.ArgumentParser(description="Generate enriched GPS flight Blender scripts (non-invasive)")
    ap.add_argument("--srt", required=True)
    ap.add_argument("--mp4", required=False, help="Optional MP4 for frame rate detection")
    ap.add_argument("--scale", type=float, default=1000.0)
    ap.add_argument("--output", default="flight_animation_enhanced.py")
    ap.add_argument("--auto-base", action="store_true", help="Derive output base name from SRT (e.g. DJI_0010_enhanced.py)")
    ap.add_argument("--markers", action="store_true", help="Emit waypoint marker augmentation script")
    ap.add_argument("--camera", action="store_true", help="Emit camera follow augmentation script")
    ap.add_argument("--csv", action="store_true", help="Export CSV of coordinates")
    ap.add_argument("--unified-only", action="store_true", help="Produce a single *_all.py unified script (base+markers+camera) and suppress separate marker/camera scripts")
    args = ap.parse_args()

    print("=== Enhanced Flight Generation (Phases 1-2 scaffold) ===")
    print(f"SRT: {args.srt}")
    # Derive base output if --auto-base requested and user didn't override default name
    base_output = args.output
    if args.auto_base and args.output == "flight_animation_enhanced.py":
        base_output = Path(args.srt).stem + "_enhanced.py"

    try:
        result = generate_flight(
            srt=args.srt,
            mp4=args.mp4,
            scale=args.scale,
            markers=args.markers,
            camera=args.camera,
            csv=args.csv,
            unified_only=args.unified_only,
            base_output=base_output,
        )
    except Exception as e:
        print(f"Generation failed: {e}")
        return

    print(f"Parsed points: {result['points']}")
    print(f"Frame rate: {result['frame_rate']}")
    print(f"Enriched Blender script: {result['base_script']}")
    print(f"Metadata JSON: {result['meta_json']}")
    if result.get('marker_script'):
        print(f"Marker script: {result['marker_script']}")
    if result.get('camera_script'):
        print(f"Camera script: {result['camera_script']}")
    if result.get('csv_file'):
        print(f"CSV: {result['csv_file']}")
    if result.get('unified_script'):
        print(f"Unified script: {result['unified_script']}")

    print("=== Done ===")


if __name__ == "__main__":  # pragma: no cover
    main()
