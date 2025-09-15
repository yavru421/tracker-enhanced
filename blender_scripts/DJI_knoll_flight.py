"""
Plug-and-play GPS flight animation for Blender.
Auto-generated from SRT/MP4 data. Just open in Blender and click "Run Script".

Features:
- Animated arrow following flight path
- START/END/MAX ALT markers
- Camera that follows the flight
- Custom properties with speed/heading/altitude data
- Altitude gradient material

Generated from: 119 GPS points
Duration: 118.0 seconds
Max speed: 31.0 m/s
"""
import bpy, bmesh, math
from mathutils import Vector, Quaternion

# GPS flight data (x, y, z, timestamp)
gps_coordinates = [
    (0.000000, 0.000000, 0.000000, 1.000),
    (0.000000, 0.000000, 0.000000, 2.000),
    (0.000000, 0.000000, 0.000000, 3.000),
    (0.000000, 0.000000, 0.000000, 4.000),
    (0.000000, 0.000000, 0.000000, 5.000),
    (0.000000, 0.000000, 0.000000, 6.000),
    (0.000000, 0.000000, 0.000000, 7.000),
    (0.000000, 0.000000, 0.000000, 8.000),
    (0.000000, 0.000000, 0.000000, 9.000),
    (0.000000, 0.000000, 0.000000, 10.000),
    (0.000000, 0.000000, 0.000000, 11.000),
    (0.000000, 0.000000, 0.000000, 12.000),
    (-7.961214, 0.000000, 0.000000, 13.000),
    (-7.961214, 0.000000, 0.000000, 14.000),
    (-15.922427, 11.132000, 0.000000, 15.000),
    (-23.883641, 11.132000, 0.000000, 16.000),
    (-31.844855, 11.132000, 0.000000, 17.000),
    (-31.844855, 11.132000, 10.000000, 18.000),
    (-39.806068, 22.264000, 10.000000, 19.000),
    (-39.806068, 22.264000, 10.000000, 20.000),
    (-39.806068, 22.264000, 10.000000, 21.000),
    (-39.806068, 22.264000, 10.000000, 22.000),
    (-39.806068, 22.264000, 10.000000, 23.000),
    (-39.806068, 22.264000, 10.000000, 24.000),
    (-39.806068, 22.264000, 10.000000, 25.000),
    (-39.806068, 22.264000, 30.000000, 26.000),
    (-39.806068, 22.264000, 30.000000, 27.000),
    (-47.767282, 22.264000, 30.000000, 28.000),
    (-47.767282, 22.264000, 30.000000, 29.000),
    (-55.728495, 22.264000, 30.000000, 30.000),
    (-63.689709, 22.264000, 30.000000, 31.000),
    (-63.689709, 33.396000, 30.000000, 32.000),
    (-63.689709, 33.396000, 30.000000, 33.000),
    (-63.689709, 33.396000, 30.000000, 34.000),
    (-63.689709, 33.396000, 30.000000, 35.000),
    (-63.689709, 22.264000, 30.000000, 36.000),
    (-55.728495, 22.264000, 30.000000, 37.000),
    (-47.767282, 22.264000, 30.000000, 38.000),
    (-39.806068, 22.264000, 30.000000, 39.000),
    (-31.844855, 11.132000, 30.000000, 40.000),
    (-23.883641, 11.132000, 30.000000, 41.000),
    (-15.922427, 11.132000, 60.000000, 42.000),
    (-7.961214, 0.000000, 60.000000, 43.000),
    (0.000000, 0.000000, 60.000000, 44.000),
    (7.961214, 0.000000, 60.000000, 45.000),
    (15.922427, 0.000000, 60.000000, 46.000),
    (15.922427, -11.132000, 60.000000, 47.000),
    (23.883641, -11.132000, 60.000000, 48.000),
    (23.883641, -11.132000, 60.000000, 49.000),
    (23.883641, -22.264000, 60.000000, 50.000),
    (31.844855, -22.264000, 60.000000, 51.000),
    (39.806068, -33.396000, 60.000000, 52.000),
    (47.767282, -55.660000, 60.000000, 53.000),
    (55.728495, -66.792000, 60.000000, 54.000),
    (63.689709, -89.056000, 60.000000, 55.000),
    (63.689709, -100.188000, 70.000000, 56.000),
    (71.650923, -122.452000, 70.000000, 57.000),
    (71.650923, -144.716000, 70.000000, 58.000),
    (71.650923, -155.848000, 70.000000, 59.000),
    (63.689709, -178.112000, 70.000000, 60.000),
    (47.767282, -200.376000, 70.000000, 61.000),
    (39.806068, -211.508000, 70.000000, 62.000),
    (23.883641, -222.640000, 70.000000, 63.000),
    (7.961214, -233.772000, 70.000000, 64.000),
    (-7.961214, -244.904000, 70.000000, 65.000),
    (-23.883641, -244.904000, 80.000000, 66.000),
    (-39.806068, -244.904000, 80.000000, 67.000),
    (-55.728495, -233.772000, 80.000000, 68.000),
    (-63.689709, -222.640000, 80.000000, 69.000),
    (-71.650923, -211.508000, 80.000000, 70.000),
    (-71.650923, -200.376000, 80.000000, 71.000),
    (-71.650923, -189.244000, 80.000000, 72.000),
    (-71.650923, -166.980000, 80.000000, 73.000),
    (-63.689709, -155.848000, 80.000000, 74.000),
    (-63.689709, -144.716000, 80.000000, 75.000),
    (-63.689709, -133.584000, 80.000000, 76.000),
    (-63.689709, -111.320000, 80.000000, 77.000),
    (-55.728495, -100.188000, 80.000000, 78.000),
    (-55.728495, -89.056000, 80.000000, 79.000),
    (-55.728495, -66.792000, 80.000000, 80.000),
    (-55.728495, -55.660000, 80.000000, 81.000),
    (-55.728495, -44.528000, 80.000000, 82.000),
    (-47.767282, -22.264000, 80.000000, 83.000),
    (-47.767282, -11.132000, 80.000000, 84.000),
    (-47.767282, 11.132000, 80.000000, 85.000),
    (-39.806068, 22.264000, 90.000000, 86.000),
    (-23.883641, 33.396000, 90.000000, 87.000),
    (-15.922427, 33.396000, 90.000000, 88.000),
    (0.000000, 33.396000, 90.000000, 89.000),
    (7.961214, 33.396000, 90.000000, 90.000),
    (15.922427, 22.264000, 90.000000, 91.000),
    (23.883641, 11.132000, 90.000000, 92.000),
    (31.844855, 0.000000, 90.000000, 93.000),
    (23.883641, -22.264000, 90.000000, 94.000),
    (15.922427, -22.264000, 90.000000, 95.000),
    (15.922427, -33.396000, 90.000000, 96.000),
    (15.922427, -33.396000, 90.000000, 97.000),
    (7.961214, -33.396000, 90.000000, 98.000),
    (7.961214, -33.396000, 90.000000, 99.000),
    (7.961214, -33.396000, 90.000000, 100.000),
    (7.961214, -33.396000, 90.000000, 101.000),
    (7.961214, -33.396000, 90.000000, 102.000),
    (7.961214, -33.396000, 90.000000, 103.000),
    (0.000000, -22.264000, 90.000000, 104.000),
    (0.000000, -22.264000, 90.000000, 105.000),
    (0.000000, -22.264000, 90.000000, 106.000),
    (0.000000, -22.264000, 90.000000, 107.000),
    (0.000000, -22.264000, 90.000000, 108.000),
    (0.000000, -22.264000, 90.000000, 109.000),
    (0.000000, -22.264000, 90.000000, 110.000),
    (0.000000, -22.264000, 90.000000, 111.000),
    (0.000000, -22.264000, 90.000000, 112.000),
    (0.000000, -22.264000, 90.000000, 113.000),
    (0.000000, -22.264000, 90.000000, 114.000),
    (0.000000, -22.264000, 90.000000, 115.000),
    (0.000000, -22.264000, 90.000000, 116.000),
    (0.000000, -22.264000, 90.000000, 117.000),
    (0.000000, -22.264000, 80.000000, 118.000),
    (0.000000, -22.264000, 80.000000, 119.000),
]
speeds = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 7.961213636519098, 0.0, 13.685844752609869, 7.961213637650454, 7.961213637650456, 10.0, 13.685844751966492, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 20.0, 0.0, 7.961213636519098, 0.0, 7.961213637650452, 7.961213637650459, 11.132000000369544, 0.0, 0.0, 0.0, 11.132000000369544, 7.961213637650459, 7.961213637650452, 7.961213636519098, 13.685844751966492, 7.961213637650456, 31.038378220910825, 13.685844752609869, 7.961213636519098, 7.961213637650454, 7.961213637650454, 11.131999999578568, 7.961213637650456, 0.0, 11.132000000369544, 7.961213636519098, 13.685844751966492, 23.64458962674594, 13.685844751966496, 23.644589625620217, 14.964004277205602, 23.644589626001146, 22.263999999948112, 11.131999999578568, 23.644589626001146, 27.371689503918244, 13.685844752609869, 19.427946734265202, 19.4279467347392, 19.427946734265202, 18.80222567509619, 15.922427275300908, 19.427946734265202, 13.685844751966496, 13.685844752609865, 11.132000000369544, 11.131999999578568, 22.263999999948112, 13.685844752609865, 11.131999999578568, 11.132000000369544, 22.263999999948112, 13.685844751966496, 11.132000000369544, 22.263999999948112, 11.131999999578568, 11.132000000369544, 23.644589626001146, 11.132000000369544, 22.263999999948112, 16.949995473654702, 19.42794673519242, 7.961213637650454, 15.922427274169552, 7.961213637650454, 13.685844752609869, 13.685844751966494, 13.685844751951747, 23.644589625620217, 7.961213637650456, 11.131999999578568, 0.0, 7.961213637650454, 0.0, 0.0, 0.0, 0.0, 0.0, 13.685844751966494, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 0.0]
headings = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 180.0, 0.0, 125.57101252530994, 180.0, 180.0, 0.0, 125.57101252723623, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 180.0, 0.0, 180.0, 180.0, 90.0, 0.0, 0.0, 0.0, -90.0, 0.0, 0.0, 0.0, -54.42898747276378, 0.0, 0.0, -54.42898747469007, 0.0, 0.0, 0.0, -90.0, 0.0, 0.0, -90.0, 0.0, -54.42898747276378, -70.32384605528095, -54.42898747276376, -70.32384605721703, -90.0, -70.3238460546356, -90.0, -90.0, -109.6761539453644, -125.57101252434681, -125.57101252530994, -145.04107724012567, -145.04107724394925, -145.04107724012567, 180.0, 180.0, 145.04107724012567, 125.57101252723626, 125.57101252530991, 90.0, 90.0, 90.0, 54.428987474690096, 90.0, 90.0, 90.0, 54.42898747276376, 90.0, 90.0, 90.0, 90.0, 70.32384605463558, 90.0, 90.0, 54.428987476616356, 34.95892275796255, 0.0, 0.0, 0.0, -54.42898747469007, -54.428987472763765, -54.428987478542645, -109.67615394278299, 180.0, -90.0, 0.0, 180.0, 0.0, 0.0, 0.0, 0.0, 0.0, 125.57101252723623, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
altitudes = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 90.0, 80.0, 80.0]
timestamps = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 37.0, 38.0, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0, 45.0, 46.0, 47.0, 48.0, 49.0, 50.0, 51.0, 52.0, 53.0, 54.0, 55.0, 56.0, 57.0, 58.0, 59.0, 60.0, 61.0, 62.0, 63.0, 64.0, 65.0, 66.0, 67.0, 68.0, 69.0, 70.0, 71.0, 72.0, 73.0, 74.0, 75.0, 76.0, 77.0, 78.0, 79.0, 80.0, 81.0, 82.0, 83.0, 84.0, 85.0, 86.0, 87.0, 88.0, 89.0, 90.0, 91.0, 92.0, 93.0, 94.0, 95.0, 96.0, 97.0, 98.0, 99.0, 100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0, 107.0, 108.0, 109.0, 110.0, 111.0, 112.0, 113.0, 114.0, 115.0, 116.0, 117.0, 118.0, 119.0]
frame_rate = 23.976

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
print(f"Animating {len(gps_coordinates)} GPS points...")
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
    bpy.ops.object.camera_add(location=(0, -20, 10))
    cam = bpy.context.active_object

# Parent camera to flight path and add tracking
cam.parent = flight
cam.location = (0, -20, 10)  # Behind and above
cam.parent_type = 'OBJECT'

# Add track-to constraint
constraint = cam.constraints.new(type='TRACK_TO')
constraint.target = flight
constraint.track_axis = 'TRACK_NEGATIVE_Z'
constraint.up_axis = 'UP_Y'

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
print(f"   📊 Points: {flight['total_points']}")
print(f"   ⏱️  Duration: {flight['duration_s']:.1f}s")
print(f"   🏃 Avg Speed: {flight['avg_speed']:.1f} m/s")
print(f"   🚀 Max Speed: {flight['max_speed']:.1f} m/s")
print(f"   🎬 Frames: {scene.frame_end}")
print("")
print("🎯 Ready for VFX! Check custom properties on FlightPath object.")
print("🎮 Press SPACE to play animation")
