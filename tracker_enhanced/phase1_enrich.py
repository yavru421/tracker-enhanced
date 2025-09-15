"""Phase 1: Data enrichment & metadata export.

Adds computations (distance, speed, heading) & JSON export + extended
Blender script generation with custom properties.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import List, Dict, Tuple

from .core import GPSPoint


def compute_enriched_metrics(blender_coords: List[Tuple[float, float, float, float]]) -> Dict[str, List[float]]:
    speeds: List[float] = []
    headings: List[float] = []  # degrees (0 = +X to +Y CCW?) We'll use atan2(dy, dx)
    distances: List[float] = []

    for i, (x, y, z, t) in enumerate(blender_coords):
        if i == 0:
            speeds.append(0.0)
            headings.append(0.0)
            distances.append(0.0)
            continue
        px, py, pz, pt = blender_coords[i - 1]
        dx = x - px
        dy = y - py
        dz = z - pz
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        dt = max(t - pt, 1e-6)
        speed = dist / dt
        heading = math.degrees(math.atan2(dy, dx))  # Blender Y forward orientation reference
        speeds.append(speed)
        headings.append(heading)
        distances.append(dist)

    return {
        "speeds": speeds,
        "headings": headings,
        "segment_distances": distances,
        "altitudes": [c[2] for c in blender_coords],
        "timestamps": [c[3] for c in blender_coords],
    }


def export_metadata(metadata: Dict, output_base: str) -> Path:
    path = Path(output_base).with_suffix("")
    json_path = Path(f"{path}_meta.json")
    json_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return json_path


def generate_enriched_blender_script(
    blender_coords: List[Tuple[float, float, float, float]],
    metadata: Dict,
    output_file: str,
    frame_rate: float,
):
    # Prepare coordinate list text
    coord_lines = [f"    ({x:.6f}, {y:.6f}, {z:.6f}, {t:.3f})," for x, y, z, t in blender_coords]
    coords_block = "[\n" + "\n".join(coord_lines) + "\n]"
    speeds = metadata["speeds"]
    headings = metadata["headings"]
    alts = metadata["altitudes"]
    timestamps = metadata["timestamps"]

    # Normalization helper for gradient (computed inside script for flexibility)
    script = f"""# Auto-generated (Phase 1 enriched) flight animation script
import bpy, bmesh, math
from mathutils import Vector, Quaternion

USE_ALTITUDE_GRADIENT = True  # Toggle gradient coloring

gps_coordinates = {coords_block}
speeds = {speeds}
headings = {headings}
altitudes = {alts}
timestamps = {timestamps}
frame_rate = {frame_rate:.3f}

def calculate_direction_rotation(current_pos, next_pos):
    direction = Vector(next_pos) - Vector(current_pos)
    if direction.length < 1e-6:
        return Quaternion((1,0,0,0))
    direction.normalize()
    up = Vector((0,1,0))
    d = direction.dot(up)
    if d > 0.999: return Quaternion((1,0,0,0))
    if d < -0.999: return Quaternion((0,0,0,1))
    axis = up.cross(direction).normalized()
    angle = math.acos(max(-1.0, min(1.0, d)))
    return Quaternion(axis, angle)

# Scene prep
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

bpy.ops.object.empty_add(type='SINGLE_ARROW', location=(0,0,0))
flight = bpy.context.active_object
flight.name = 'FlightPath'
flight.empty_display_size = 2.0

# Custom properties for VFX/data reference
flight['speeds'] = speeds
flight['headings'] = headings
flight['altitudes'] = altitudes
flight['timestamps'] = timestamps
flight['avg_speed'] = sum(speeds)/max(len(speeds),1)
flight['max_speed'] = max(speeds) if speeds else 0.0
flight['duration_s'] = (timestamps[-1]-timestamps[0]) if timestamps else 0.0

scene = bpy.context.scene
scene.render.fps = int(frame_rate)
scene.frame_end = int(max(c[3] for c in gps_coordinates)*frame_rate)+10

for i,(x,y,z,t) in enumerate(gps_coordinates):
    f = int(t*frame_rate)+1
    flight.location = (x,y,z)
    flight.keyframe_insert('location', frame=f)
    if i < len(gps_coordinates)-1:
        rot = calculate_direction_rotation((x,y,z), gps_coordinates[i+1][:3])
    elif i>0:
        rot = calculate_direction_rotation(gps_coordinates[i-1][:3], (x,y,z))
    else:
        rot = Quaternion((1,0,0,0))
    flight.rotation_quaternion = rot
    flight.keyframe_insert('rotation_quaternion', frame=f)

# Path mesh
mesh = bpy.data.meshes.new('FlightPathMesh')
obj = bpy.data.objects.new('FlightPathVisualization', mesh)
bpy.context.collection.objects.link(obj)
bm = bmesh.new()
verts=[]
for x,y,z,_ in gps_coordinates:
    verts.append(bm.verts.new((x,y,z)))
for i in range(len(verts)-1):
    bm.edges.new((verts[i], verts[i+1]))
bm.to_mesh(mesh); bm.free()

# Material with optional altitude gradient
mat = bpy.data.materials.new('FlightPathMaterial')
mat.use_nodes = True
nt = mat.node_tree
for n in nt.nodes: nt.nodes.remove(n)
emission = nt.nodes.new('ShaderNodeEmission')
output = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(emission.outputs[0], output.inputs[0])
if USE_ALTITUDE_GRADIENT and altitudes:
    cramp = nt.nodes.new('ShaderNodeValToRGB')
    cramp.color_ramp.elements[0].position = 0.0
    cramp.color_ramp.elements[0].color = (0.1,0.2,1.0,1.0)  # low = blue
    cramp.color_ramp.elements[1].position = 1.0
    cramp.color_ramp.elements[1].color = (1.0,0.2,0.1,1.0)  # high = red
    alt_min = min(altitudes); alt_max = max(altitudes); span = (alt_max-alt_min) or 1.0
    val = nt.nodes.new('ShaderNodeValue')
    # NOTE: This uses a driver approach placeholder; dynamic per-vertex gradient would require geometry nodes.
    val.outputs[0].default_value = 0.5
    nt.links.new(val.outputs[0], cramp.inputs[0])
    nt.links.new(cramp.outputs[0], emission.inputs[0])
else:
    emission.inputs[0].default_value = (1.0,0.2,0.2,1.0)
    emission.inputs[1].default_value = 2.0
obj.data.materials.append(mat)

print('Enriched flight path created:')
print(f' Points: {{len(gps_coordinates)}}')
print(f' Duration (s): {{flight["duration_s"]:.2f}} Avg speed: {{flight["avg_speed"]:.2f}} Max: {{flight["max_speed"]:.2f}}')
"""
    Path(output_file).write_text(script, encoding="utf-8")

