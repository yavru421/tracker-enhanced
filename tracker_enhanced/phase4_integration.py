"""Phase 4 scaffold: Camera & compositing integration."""
from __future__ import annotations
from pathlib import Path
from typing import List, Tuple


def generate_camera_follow_script(
    blender_coords: List[Tuple[float, float, float, float]],
    output_file: str,
    distance_back: float = 20.0,
    height: float = 10.0,
):
    script = f"""# Phase 4 camera follow augmentation
import bpy
flight = bpy.data.objects.get('FlightPath')
if flight is None:
    print('FlightPath object not found; run base script first.')
else:
    # Add camera if missing
    cam = None
    for o in bpy.data.objects:
        if o.type == 'CAMERA':
            cam = o; break
    if cam is None:
        bpy.ops.object.camera_add(location=(0,-{distance_back},{height}))
        cam = bpy.context.active_object
    cam.parent = flight
    cam.location = (0,-{distance_back},{height})
    c = cam.constraints.new('TRACK_TO')
    c.target = flight
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    print('Camera follow setup complete (Phase 4).')
"""
    Path(output_file).write_text(script, encoding="utf-8")


def export_csv(blender_coords: List[Tuple[float, float, float, float]], output_file: str):
    lines = ["frame,x,y,z,time_s"]
    # Assume 1 second == 1 frame placeholder; real frame rate handled in Phase 1 script properties
    for x, y, z, t in blender_coords:
        lines.append(f"{int(t)+1},{x:.6f},{y:.6f},{z:.6f},{t:.3f}")
    Path(output_file).write_text("\n".join(lines), encoding="utf-8")
