# Unified script generated from 46.SRT
# Frame rate: 23.976
# Scale: 1000.0

# Auto-generated (Phase 1 enriched) flight animation script
import bpy, bmesh, math
from mathutils import Vector, Quaternion

USE_ALTITUDE_GRADIENT = True  # Toggle gradient coloring

gps_coordinates = [
    (0.000000, 0.000000, 0.000000, 1.000),
    (0.000000, 0.000000, 0.000000, 2.000),
    (0.000000, 0.000000, 0.000000, 3.000),
    (0.000000, 0.000000, 0.000000, 4.000),
    (0.000000, 0.000000, -10.000000, 5.000),
    (0.000000, 0.000000, -10.000000, 6.000),
    (0.000000, 0.000000, -10.000000, 7.000),
    (0.000000, 0.000000, -10.000000, 8.000),
    (0.000000, 0.000000, -10.000000, 9.000),
    (0.000000, 0.000000, -10.000000, 10.000),
    (0.000000, 0.000000, -10.000000, 11.000),
    (0.000000, 0.000000, -10.000000, 12.000),
    (0.000000, 0.000000, -10.000000, 13.000),
    (0.000000, 0.000000, -10.000000, 14.000),
    (0.000000, 0.000000, 0.000000, 15.000),
    (0.000000, 0.000000, 0.000000, 16.000),
    (0.000000, 0.000000, -10.000000, 17.000),
    (-7.961186, -11.132000, -10.000000, 18.000),
    (-7.961186, -11.132000, 0.000000, 19.000),
    (-7.961186, -11.132000, 0.000000, 20.000),
    (-15.922373, -11.132000, 0.000000, 21.000),
    (-15.922373, -11.132000, 10.000000, 22.000),
    (-15.922373, -11.132000, 20.000000, 23.000),
    (-15.922373, -11.132000, 20.000000, 24.000),
    (-15.922373, -11.132000, 20.000000, 25.000),
    (-15.922373, -11.132000, 20.000000, 26.000),
    (-23.883559, -11.132000, 20.000000, 27.000),
    (-23.883559, -11.132000, 20.000000, 28.000),
    (-23.883559, -11.132000, 20.000000, 29.000),
    (-23.883559, -11.132000, 20.000000, 30.000),
    (-15.922373, -11.132000, 20.000000, 31.000),
    (-7.961186, -11.132000, 20.000000, 32.000),
    (-7.961186, -11.132000, 20.000000, 33.000),
    (0.000000, -11.132000, 20.000000, 34.000),
    (7.961186, 0.000000, 20.000000, 35.000),
    (7.961186, 0.000000, 20.000000, 36.000),
    (15.922373, 11.132000, 20.000000, 37.000),
    (15.922373, 11.132000, 20.000000, 38.000),
    (15.922373, 11.132000, 20.000000, 39.000),
    (23.883559, 11.132000, 20.000000, 40.000),
    (23.883559, 11.132000, 20.000000, 41.000),
    (31.844746, 22.264000, 20.000000, 42.000),
    (39.805932, 11.132000, 20.000000, 43.000),
    (39.805932, 11.132000, 20.000000, 44.000),
    (39.805932, 11.132000, 20.000000, 45.000),
    (39.805932, 0.000000, 20.000000, 46.000),
    (39.805932, 0.000000, 20.000000, 47.000),
    (31.844746, 0.000000, 20.000000, 48.000),
    (31.844746, -11.132000, 20.000000, 49.000),
    (23.883559, -11.132000, 20.000000, 50.000),
    (15.922373, -11.132000, 20.000000, 51.000),
    (15.922373, -11.132000, 20.000000, 52.000),
    (7.961186, -11.132000, 20.000000, 53.000),
]
speeds = [0.0, 0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 0.0, 10.0, 13.685828952649068, 10.0, 0.0, 7.961186477564149, 10.0, 10.0, 0.0, 0.0, 0.0, 7.96118647756415, 0.0, 0.0, 0.0, 7.96118647756415, 7.961186477564149, 0.0, 7.961186477564149, 13.685828951990949, 0.0, 13.685828953292445, 0.0, 0.0, 7.961186477564151, 0.0, 13.685828952649068, 13.685828951990947, 0.0, 0.0, 11.132000000369544, 0.0, 7.961186476432793, 11.131999999578568, 7.961186477564148, 7.961186477564151, 0.0, 7.961186477564149]
headings = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -125.57092003947676, 0.0, 0.0, 180.0, 0.0, 0.0, 0.0, 0.0, 0.0, 180.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 54.429079964375816, 0.0, 54.42907996244953, 0.0, 0.0, 0.0, 0.0, 54.42907996052324, -54.42907996437583, 0.0, 0.0, -90.0, 0.0, 180.0, -90.0, 180.0, 180.0, 0.0, 180.0]
altitudes = [0.0, 0.0, 0.0, 0.0, -10.0, -10.0, -10.0, -10.0, -10.0, -10.0, -10.0, -10.0, -10.0, -10.0, 0.0, 0.0, -10.0, -10.0, 0.0, 0.0, 0.0, 10.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0]
timestamps = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 37.0, 38.0, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0, 45.0, 46.0, 47.0, 48.0, 49.0, 50.0, 51.0, 52.0, 53.0]
frame_rate = 23.976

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
print(f' Points: {len(gps_coordinates)}')
print(f' Duration (s): {flight["duration_s"]:.2f} Avg speed: {flight["avg_speed"]:.2f} Max: {flight["max_speed"]:.2f}')


# ==== MARKERS SECTION ====



# ==== CAMERA SECTION ====

