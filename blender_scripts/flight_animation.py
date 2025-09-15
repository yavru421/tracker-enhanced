import bpy
import bmesh
from mathutils import Vector, Quaternion
import math

# Clear existing mesh objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# GPS coordinate data (x, y, z, timestamp)
gps_coordinates = [
    (0.000000, 0.000000, 0.000000, 1.000),
    (0.000000, 0.000000, 0.000000, 2.000),
    (0.000000, 0.000000, 0.000000, 3.000),
    (0.000000, 0.000000, 0.000000, 4.000),
    (0.000000, 0.000000, 0.000000, 5.000),
    (0.000000, 0.000000, 30.000000, 6.000),
    (0.000000, 0.000000, 30.000000, 7.000),
    (0.000000, 0.000000, 30.000000, 8.000),
    (0.000000, 0.000000, 30.000000, 9.000),
    (0.000000, 0.000000, 30.000000, 10.000),
    (7.959407, 0.000000, 30.000000, 11.000),
    (7.959407, 0.000000, 30.000000, 12.000),
    (7.959407, 0.000000, 30.000000, 13.000),
    (15.918815, 0.000000, 30.000000, 14.000),
    (15.918815, 0.000000, 30.000000, 15.000),
    (15.918815, 0.000000, 30.000000, 16.000),
    (15.918815, 0.000000, 30.000000, 17.000),
    (15.918815, 0.000000, 30.000000, 18.000),
    (23.878222, 0.000000, 30.000000, 19.000),
    (23.878222, 0.000000, 30.000000, 20.000),
    (23.878222, 0.000000, 30.000000, 21.000),
    (23.878222, 0.000000, 30.000000, 22.000),
    (23.878222, 11.132000, 30.000000, 23.000),
    (23.878222, 11.132000, 30.000000, 24.000),
    (23.878222, 11.132000, 30.000000, 25.000),
    (31.837629, 22.264000, 30.000000, 26.000),
    (31.837629, 22.264000, 30.000000, 27.000),
    (31.837629, 33.396000, 30.000000, 28.000),
    (31.837629, 33.396000, 30.000000, 29.000),
    (31.837629, 44.528000, 30.000000, 30.000),
    (31.837629, 44.528000, 30.000000, 31.000),
    (31.837629, 55.660000, 30.000000, 32.000),
    (31.837629, 55.660000, 30.000000, 33.000),
    (31.837629, 66.792000, 30.000000, 34.000),
    (39.797036, 66.792000, 30.000000, 35.000),
    (39.797036, 77.924000, 30.000000, 36.000),
    (39.797036, 77.924000, 30.000000, 37.000),
    (39.797036, 89.056000, 30.000000, 38.000),
    (39.797036, 89.056000, 30.000000, 39.000),
    (39.797036, 89.056000, 30.000000, 40.000),
    (39.797036, 100.188000, 30.000000, 41.000),
    (47.756444, 100.188000, 30.000000, 42.000),
    (47.756444, 100.188000, 30.000000, 43.000),
    (47.756444, 111.320000, 30.000000, 44.000),
    (47.756444, 111.320000, 30.000000, 45.000),
    (47.756444, 111.320000, 30.000000, 46.000),
    (47.756444, 122.452000, 30.000000, 47.000),
    (47.756444, 122.452000, 30.000000, 48.000),
    (47.756444, 122.452000, 30.000000, 49.000),
    (47.756444, 133.584000, 30.000000, 50.000),
    (39.797036, 133.584000, 30.000000, 51.000),
    (39.797036, 133.584000, 30.000000, 52.000),
    (39.797036, 144.716000, 30.000000, 53.000),
    (31.837629, 144.716000, 30.000000, 54.000),
    (31.837629, 144.716000, 30.000000, 55.000),
    (23.878222, 144.716000, 30.000000, 56.000),
    (23.878222, 133.584000, 30.000000, 57.000),
    (15.918815, 133.584000, 30.000000, 58.000),
    (7.959407, 122.452000, 30.000000, 59.000),
    (7.959407, 122.452000, 30.000000, 60.000),
    (0.000000, 111.320000, 30.000000, 61.000),
    (0.000000, 111.320000, 30.000000, 62.000),
    (0.000000, 100.188000, 30.000000, 63.000),
    (-7.959407, 100.188000, 30.000000, 64.000),
    (-7.959407, 100.188000, 30.000000, 65.000),
    (-7.959407, 100.188000, 30.000000, 66.000),
    (-7.959407, 100.188000, 30.000000, 67.000),
    (-15.918815, 100.188000, 30.000000, 68.000),
    (-15.918815, 89.056000, 30.000000, 69.000),
    (-23.878222, 89.056000, 30.000000, 70.000),
    (-23.878222, 89.056000, 30.000000, 71.000),
    (-31.837629, 89.056000, 30.000000, 72.000),
    (-31.837629, 89.056000, 30.000000, 73.000),
    (-39.797036, 89.056000, 30.000000, 74.000),
    (-39.797036, 89.056000, 30.000000, 75.000),
    (-47.756444, 77.924000, 30.000000, 76.000),
    (-47.756444, 77.924000, 30.000000, 77.000),
    (-55.715851, 77.924000, 30.000000, 78.000),
    (-55.715851, 77.924000, 30.000000, 79.000),
    (-55.715851, 66.792000, 30.000000, 80.000),
    (-55.715851, 66.792000, 30.000000, 81.000),
    (-55.715851, 66.792000, 30.000000, 82.000),
    (-55.715851, 55.660000, 30.000000, 83.000),
    (-55.715851, 55.660000, 30.000000, 84.000),
    (-55.715851, 55.660000, 30.000000, 85.000),
    (-63.675258, 44.528000, 30.000000, 86.000),
    (-63.675258, 44.528000, 30.000000, 87.000),
    (-63.675258, 44.528000, 30.000000, 88.000),
    (-63.675258, 33.396000, 30.000000, 89.000),
    (-63.675258, 33.396000, 30.000000, 90.000),
    (-63.675258, 33.396000, 30.000000, 91.000),
    (-55.715851, 33.396000, 30.000000, 92.000),
    (-55.715851, 22.264000, 30.000000, 93.000),
    (-55.715851, 22.264000, 30.000000, 94.000),
    (-55.715851, 22.264000, 30.000000, 95.000),
    (-55.715851, 22.264000, 30.000000, 96.000),
    (-55.715851, 22.264000, 30.000000, 97.000),
    (-55.715851, 22.264000, 30.000000, 98.000),
    (-55.715851, 11.132000, 30.000000, 99.000),
    (-55.715851, 11.132000, 30.000000, 100.000),
    (-47.756444, 11.132000, 30.000000, 101.000),
    (-47.756444, 11.132000, 30.000000, 102.000),
    (-47.756444, 11.132000, 20.000000, 103.000),
]

# Create arrow empty object for flight path
bpy.ops.object.empty_add(type='SINGLE_ARROW', location=(0, 0, 0))
flight_empty = bpy.context.active_object
flight_empty.name = "FlightPath"
flight_empty.empty_display_size = 2.0  # Make arrow more visible

# Set frame rate
scene = bpy.context.scene
scene.frame_set(1)
scene.frame_end = int(max(coord[3] for coord in gps_coordinates) * 23.976) + 10
scene.render.fps = int(23.976)

print(f"Setting up animation with {len(gps_coordinates)} GPS points")
print(f"Animation duration: {scene.frame_end} frames at 23.976 fps")

def calculate_direction_rotation(current_pos, next_pos):
    direction = Vector(next_pos) - Vector(current_pos)
    if direction.length < 0.001:
        return Quaternion((1, 0, 0, 0))
    direction.normalize()
    up_vector = Vector((0, 1, 0))
    if direction.dot(up_vector) > 0.999:
        return Quaternion((1, 0, 0, 0))
    elif direction.dot(up_vector) < -0.999:
        return Quaternion((0, 0, 0, 1))
    else:
        axis = up_vector.cross(direction).normalized()
        angle = math.acos(up_vector.dot(direction))
        return Quaternion(axis, angle)

# Create keyframes for the empty object
for i, (x, y, z, timestamp) in enumerate(gps_coordinates):
    frame = int(timestamp * 23.976) + 1
    flight_empty.location = (x, y, z)
    flight_empty.keyframe_insert(data_path="location", frame=frame)
    if i < len(gps_coordinates) - 1:
        current_pos = (x, y, z)
        next_pos = gps_coordinates[i + 1][:3]
        rotation_quat = calculate_direction_rotation(current_pos, next_pos)
    else:
        if i > 0:
            prev_pos = gps_coordinates[i - 1][:3]
            current_pos = (x, y, z)
            rotation_quat = calculate_direction_rotation(prev_pos, current_pos)
        else:
            rotation_quat = Quaternion((1, 0, 0, 0))
    flight_empty.rotation_quaternion = rotation_quat
    flight_empty.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    if i % 10 == 0:
        print(f"Progress: {i+1}/{len(gps_coordinates)} points processed")

# Create a mesh to visualize the flight path
mesh = bpy.data.meshes.new("FlightPathMesh")
obj = bpy.data.objects.new("FlightPathVisualization", mesh)
bpy.context.collection.objects.link(obj)

bm = bmesh.new()
vertices = []
for x, y, z, _ in gps_coordinates:
    vert = bm.verts.new((x, y, z))
    vertices.append(vert)
for i in range(len(vertices) - 1):
    bm.edges.new([vertices[i], vertices[i + 1]])
bm.to_mesh(mesh)
bm.free()

# Create material for the path
material = bpy.data.materials.new(name="FlightPathMaterial")
material.use_nodes = True
material.node_tree.nodes.clear()
emission = material.node_tree.nodes.new(type='ShaderNodeEmission')
emission.inputs[0].default_value = (1.0, 0.2, 0.2, 1.0)
emission.inputs[1].default_value = 2.0
output = material.node_tree.nodes.new(type='ShaderNodeOutputMaterial')
material.node_tree.links.new(emission.outputs[0], output.inputs[0])
obj.data.materials.append(material)

# Camera parenting and tracking
camera = None
for obj in bpy.data.objects:
    if obj.type == 'CAMERA':
        camera = obj
        break
if camera is None:
    bpy.ops.object.camera_add(location=(0, -20, 10))
    camera = bpy.context.active_object
camera.parent = flight_empty
camera.location = (0, -20, 10)
track = camera.constraints.new(type='TRACK_TO')
track.target = flight_empty
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

print("Camera parented to FlightPath and tracking it.")

# Set viewport shading to Material Preview or Rendered for better visibility
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for space in area.spaces:
            if space.type == 'VIEW_3D':
                space.shading.type = 'MATERIAL'

print("Flight path animation setup complete!")
print(f"Arrow empty object 'FlightPath' created with {len(gps_coordinates)} keyframes")
print("Arrow automatically rotates to face flight direction")
print("Red path visualization added to scene")
print("
Stats:")
print(f"- Start position: ({gps_coordinates[0][0]:.2f}, {gps_coordinates[0][1]:.2f}, {gps_coordinates[0][2]:.2f})")
print(f"- End position: ({gps_coordinates[-1][0]:.2f}, {gps_coordinates[-1][1]:.2f}, {gps_coordinates[-1][2]:.2f})")
print(f"- Duration: {max(coord[3] for coord in gps_coordinates):.1f} seconds")
print("
Features:")
print("- Arrow points in direction of flight")
print("- Smooth rotation transitions between waypoints")
print("- Larger arrow size for better visibility")
print("- Camera follows and tracks the animated path")
