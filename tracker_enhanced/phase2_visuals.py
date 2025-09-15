"""Phase 2: Visual differentiation (markers, gradient extensions).

Currently supplements Phase 1 output by generating an auxiliary script
that can be appended / run after base enriched script to add waypoint
empties and labels.
"""
from __future__ import annotations
from pathlib import Path
from typing import List, Tuple


def generate_waypoint_marker_script(
    blender_coords: List[Tuple[float, float, float, float]],
    output_file: str,
    max_altitude_marker: bool = True,
    label_font_size: int = 14,
):
    if not blender_coords:
        Path(output_file).write_text("# No coordinates for markers\n")
        return
    max_alt_index = max(range(len(blender_coords)), key=lambda i: blender_coords[i][2]) if max_altitude_marker else 0
    script = f"""# Phase 2 marker augmentation script
import bpy

coords = {[(x,y,z,t) for x,y,z,t in blender_coords]}
max_alt_index = {max_alt_index}

def add_text(name, text, location):
    curve = bpy.data.curves.new(type='FONT', name=name)
    obj = bpy.data.objects.new(name, curve)
    curve.body = text
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj

# Start marker
if coords:
    sx,sy,sz,_ = coords[0]
    add_text('StartMarker', 'START', (sx,sy,sz+1.0))

# End marker
ex,ey,ez,_ = coords[-1]
add_text('EndMarker', 'END', (ex,ey,ez+1.0))

# Max altitude marker
if 0 <= max_alt_index < len(coords):
    mx,my,mz,_ = coords[max_alt_index]
    add_text('MaxAlt', 'MAX ALT', (mx,my,mz+1.5))

print('Waypoint markers added (Phase 2).')
"""
    Path(output_file).write_text(script, encoding="utf-8")

