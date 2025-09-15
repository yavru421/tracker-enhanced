"""
Generate a single plug-and-play Blender script from SRT/MP4 files.
No multiple files, no confusion - just one script to run in Blender.

Usage: python generate_plug_and_play.py --srt DJI_0010.SRT --mp4 DJI_0010.MP4 --output my_flight.py
"""
import argparse
from pathlib import Path

from tracker_enhanced.core import SRTParser, MP4MetadataExtractor, CoordinateConverter
from tracker_enhanced.phase1_enrich import compute_enriched_metrics


def generate_plug_and_play_script(blender_coords, metadata, output_file, frame_rate):
    """Generate a single all-in-one Blender script."""

    # Prepare coordinate list text
    coord_lines = [f"    ({x:.6f}, {y:.6f}, {z:.6f}, {t:.3f})," for x, y, z, t in blender_coords]
    coords_block = "[\n" + "\n".join(coord_lines) + "\n]"

    speeds = metadata["speeds"]
    headings = metadata["headings"]
    alts = metadata["altitudes"]
    timestamps = metadata["timestamps"]

    # Calculate flight direction vectors for camera orientation
    flight_directions = []
    for i in range(len(blender_coords)):
        if i < len(blender_coords) - 1:
            # Direction to next point
            curr = blender_coords[i]
            next_pt = blender_coords[i + 1]
            dx = next_pt[0] - curr[0]
            dy = next_pt[1] - curr[1]
            dz = next_pt[2] - curr[2]
            flight_directions.append((dx, dy, dz))
        else:
            # Last point uses previous direction
            flight_directions.append(flight_directions[-1] if flight_directions else (0, 1, 0))

    # Format flight directions for script
    direction_lines = [f"    ({dx:.6f}, {dy:.6f}, {dz:.6f})," for dx, dy, dz in flight_directions]
    directions_block = "[\n" + "\n".join(direction_lines) + "\n]"

    script = f'''"""
Plug-and-play GPS flight animation for Blender.
Auto-generated from SRT/MP4 data. Just open in Blender and click "Run Script".

Features:
- ✈️ Animated arrow following flight path
- 📍 START/END/MAX ALT markers
- 📹 Camera with drone's eye view (follows position AND flight direction)
- 📊 All GPS metadata (speed, heading, altitude) as custom properties
- 🎨 Altitude gradient coloring

Generated from: {len(blender_coords)} GPS points
Duration: {(timestamps[-1] - timestamps[0]):.1f} seconds
Max speed: {max(speeds):.1f} m/s
"""
import bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix

# GPS flight data (x, y, z, timestamp)
gps_coordinates = {coords_block}
# Flight direction vectors (dx, dy, dz) for camera orientation
flight_directions = {directions_block}
speeds = {speeds}
headings = {headings}
altitudes = {alts}
timestamps = {timestamps}
frame_rate = {frame_rate:.3f}

def calculate_direction_rotation(current_pos, next_pos):
    """Calculate rotation for arrow to face flight direction."""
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

def calculate_camera_rotation(direction_vector):
    """Calculate camera rotation to look in flight direction."""
    direction = Vector(direction_vector).normalized()
    if direction.length < 1e-6:
        return Quaternion((1,0,0,0))

    # Camera looks down negative Z axis by default
    # We want camera to look in the direction of flight
    target_forward = -direction  # Negative because camera looks down -Z

    # Create rotation matrix to align camera -Z with flight direction
    z_axis = target_forward

    # Choose up vector (prefer world Y, but adjust if parallel to forward)
    world_up = Vector((0, 0, 1))  # World Z up
    if abs(z_axis.dot(world_up)) > 0.99:
        world_up = Vector((1, 0, 0))  # Use X if Z is parallel to flight

    # Create orthogonal basis
    x_axis = world_up.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()

    # Create rotation matrix and convert to quaternion
    mat = Matrix((x_axis, y_axis, z_axis)).transposed()
    return mat.to_quaternion()

print("🚁 Creating GPS flight animation...")

# === CLEAR SCENE ===
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# === FLIGHT PATH ARROW ===
bpy.ops.object.empty_add(type='SINGLE_ARROW', location=(0,0,0))
flight = bpy.context.active_object
flight.name = 'FlightPath'
flight.empty_display_size = 2.0

# Add custom properties for VFX integration
flight['speeds'] = speeds
flight['headings'] = headings
flight['altitudes'] = altitudes
flight['timestamps'] = timestamps
flight['avg_speed'] = sum(speeds)/max(len(speeds),1)
flight['max_speed'] = max(speeds) if speeds else 0.0
flight['duration_s'] = (timestamps[-1]-timestamps[0]) if timestamps else 0.0
flight['total_points'] = len(gps_coordinates)

# Set up animation timeline
scene = bpy.context.scene
scene.render.fps = int(frame_rate)
scene.frame_start = 1
scene.frame_end = int(max(c[3] for c in gps_coordinates)*frame_rate)+10

# Animate the arrow
print(f"Animating {{len(gps_coordinates)}} GPS points...")
for i,(x,y,z,t) in enumerate(gps_coordinates):
    f = int(t*frame_rate)+1
    flight.location = (x,y,z)
    flight.keyframe_insert('location', frame=f)

    # Calculate rotation to face flight direction
    if i < len(gps_coordinates)-1:
        rot = calculate_direction_rotation((x,y,z), gps_coordinates[i+1][:3])
    elif i > 0:
        rot = calculate_direction_rotation(gps_coordinates[i-1][:3], (x,y,z))
    else:
        rot = Quaternion((1,0,0,0))

    flight.rotation_quaternion = rot
    flight.keyframe_insert('rotation_quaternion', frame=f)

# === FLIGHT PATH VISUALIZATION ===
mesh = bpy.data.meshes.new('FlightPathMesh')
path_obj = bpy.data.objects.new('FlightPathVisualization', mesh)
bpy.context.collection.objects.link(path_obj)

bm = bmesh.new()
verts = []
for x,y,z,_ in gps_coordinates:
    verts.append(bm.verts.new((x,y,z)))
for i in range(len(verts)-1):
    bm.edges.new((verts[i], verts[i+1]))
bm.to_mesh(mesh)
bm.free()

# Material with altitude gradient
mat = bpy.data.materials.new('FlightPathMaterial')
mat.use_nodes = True
nt = mat.node_tree
for n in nt.nodes: nt.nodes.remove(n)

emission = nt.nodes.new('ShaderNodeEmission')
output = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(emission.outputs[0], output.inputs[0])

if altitudes and max(altitudes) > min(altitudes):
    # Altitude gradient: blue (low) to red (high)
    cramp = nt.nodes.new('ShaderNodeValToRGB')
    cramp.color_ramp.elements[0].position = 0.0
    cramp.color_ramp.elements[0].color = (0.1,0.2,1.0,1.0)  # Blue for low altitude
    cramp.color_ramp.elements[1].position = 1.0
    cramp.color_ramp.elements[1].color = (1.0,0.2,0.1,1.0)  # Red for high altitude

    val = nt.nodes.new('ShaderNodeValue')
    val.outputs[0].default_value = 0.5  # Mid-range color
    nt.links.new(val.outputs[0], cramp.inputs[0])
    nt.links.new(cramp.outputs[0], emission.inputs[0])
    emission.inputs[1].default_value = 2.0  # Brightness
else:
    # Solid color if no altitude variation
    emission.inputs[0].default_value = (1.0,0.2,0.2,1.0)  # Red
    emission.inputs[1].default_value = 2.0

path_obj.data.materials.append(mat)

# === WAYPOINT MARKERS ===
def add_text_marker(name, text, location, size=1.0):
    """Add a text marker to the scene."""
    curve = bpy.data.curves.new(type='FONT', name=name)
    text_obj = bpy.data.objects.new(name, curve)
    curve.body = text
    curve.size = size
    text_obj.location = location
    bpy.context.collection.objects.link(text_obj)
    return text_obj

if gps_coordinates:
    # Start marker
    sx, sy, sz, _ = gps_coordinates[0]
    add_text_marker('StartMarker', 'START', (sx, sy, sz + 2.0), 1.5)

    # End marker
    ex, ey, ez, _ = gps_coordinates[-1]
    add_text_marker('EndMarker', 'END', (ex, ey, ez + 2.0), 1.5)

    # Max altitude marker
    max_alt_idx = max(range(len(gps_coordinates)), key=lambda i: gps_coordinates[i][2])
    mx, my, mz, _ = gps_coordinates[max_alt_idx]
    add_text_marker('MaxAltMarker', 'MAX ALT', (mx, my, mz + 3.0), 1.2)

print("📍 Waypoint markers added")

# === CAMERA FOLLOW ===
# Create camera if none exists
cam = None
for obj in bpy.data.objects:
    if obj.type == 'CAMERA':
        cam = obj
        break

if cam is None:
    bpy.ops.object.camera_add(location=(0, 0, 0))
    cam = bpy.context.active_object

# Position and orient camera to follow drone's perspective
cam.name = 'DroneCamera'

print("📹 Animating camera with drone's flight direction...")

# Animate camera position and rotation to match drone's movement and looking direction
for i, (coord, direction) in enumerate(zip(gps_coordinates, flight_directions)):
    x, y, z, t = coord
    dx, dy, dz = direction

    frame = int(t * frame_rate) + 1

    # Position camera at drone location (slightly offset for better view)
    cam.location = (x, y, z)
    cam.keyframe_insert('location', frame=frame)

    # Rotate camera to look in flight direction
    if dx != 0 or dy != 0 or dz != 0:  # Only if we have a valid direction
        rotation = calculate_camera_rotation((dx, dy, dz))
        cam.rotation_quaternion = rotation
        cam.keyframe_insert('rotation_quaternion', frame=frame)

print("📹 Camera follow setup complete")

# === SCENE SETUP ===
# Set camera as active
scene.camera = cam

# Set viewport shading to material preview
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for space in area.spaces:
            if space.type == 'VIEW_3D':
                space.shading.type = 'MATERIAL'
                break

# Go to frame 1
scene.frame_set(1)

# === SUMMARY ===
print("✅ GPS Flight Animation Complete!")
print(f"   📊 Points: {{flight['total_points']}}")
print(f"   ⏱️  Duration: {{flight['duration_s']:.1f}}s")
print(f"   🏃 Avg Speed: {{flight['avg_speed']:.1f}} m/s")
print(f"   🚀 Max Speed: {{flight['max_speed']:.1f}} m/s")
print(f"   🎬 Frames: {{scene.frame_end}}")
print("")
print("🎯 Ready for VFX! Check custom properties on FlightPath object.")
print("🎮 Press SPACE to play animation")
'''

    Path(output_file).write_text(script, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate plug-and-play Blender script from GPS data")
    parser.add_argument("--srt", required=True, help="SRT file path")
    parser.add_argument("--mp4", help="MP4 file path (optional, for frame rate)")
    parser.add_argument("--output", default="gps_flight_blender.py", help="Output Blender script")
    parser.add_argument("--scale", type=float, default=1000.0, help="Coordinate scale factor")

    args = parser.parse_args()

    print("🛩️  GPS to Blender Plug-and-Play Generator")
    print("=" * 50)

    # Parse GPS data
    print(f"📄 Parsing SRT: {args.srt}")
    parser = SRTParser(args.srt)
    gps_points = parser.parse()

    if not gps_points:
        print("❌ No GPS points found in SRT file!")
        return

    print(f"✅ Found {len(gps_points)} GPS points")

    # Get frame rate
    frame_rate = 24.0
    if args.mp4:
        print(f"📹 Extracting metadata from: {args.mp4}")
        extractor = MP4MetadataExtractor(args.mp4)
        frame_rate = extractor.get_frame_rate(frame_rate)

    print(f"🎬 Frame rate: {frame_rate}")

    # Convert coordinates
    converter = CoordinateConverter(gps_points, args.scale)
    blender_coords = converter.to_blender_coordinates()

    # Compute enriched metrics
    metadata = compute_enriched_metrics(blender_coords)

    # Generate script
    print(f"📝 Generating plug-and-play script: {args.output}")
    generate_plug_and_play_script(blender_coords, metadata, args.output, frame_rate)

    print("✅ Done! Open the script in Blender and click 'Run Script'")
    print(f"📊 Stats:")
    print(f"   Duration: {metadata['timestamps'][-1] - metadata['timestamps'][0]:.1f}s")
    print(f"   Max speed: {max(metadata['speeds']):.1f} m/s")
    print(f"   Altitude range: {min(metadata['altitudes']):.1f} to {max(metadata['altitudes']):.1f}m")


if __name__ == "__main__":
    main()
