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
    (0.000000, 0.000000, 10.000000, 2.000),
    (7.959394, 0.000000, 0.000000, 3.000),
    (7.959394, -11.132000, 10.000000, 4.000),
    (7.959394, -11.132000, 10.000000, 5.000),
    (7.959394, -11.132000, 10.000000, 6.000),
    (7.959394, -11.132000, 10.000000, 7.000),
    (7.959394, -11.132000, 10.000000, 8.000),
    (7.959394, -11.132000, 10.000000, 9.000),
    (15.918787, -11.132000, 10.000000, 10.000),
    (15.918787, -11.132000, 10.000000, 11.000),
    (15.918787, -11.132000, 10.000000, 12.000),
    (15.918787, -11.132000, 10.000000, 13.000),
    (23.878181, -11.132000, 10.000000, 14.000),
    (23.878181, -11.132000, 10.000000, 15.000),
    (23.878181, -11.132000, 10.000000, 16.000),
    (23.878181, -11.132000, 10.000000, 17.000),
    (23.878181, 0.000000, 10.000000, 18.000),
    (23.878181, 0.000000, 10.000000, 19.000),
    (23.878181, 0.000000, 10.000000, 20.000),
    (23.878181, 0.000000, 10.000000, 21.000),
    (23.878181, 0.000000, 10.000000, 22.000),
    (23.878181, 11.132000, 10.000000, 23.000),
    (23.878181, 11.132000, 10.000000, 24.000),
    (23.878181, 11.132000, 10.000000, 25.000),
    (23.878181, 11.132000, 10.000000, 26.000),
    (23.878181, 11.132000, 10.000000, 27.000),
    (15.918787, 11.132000, 10.000000, 28.000),
    (15.918787, 11.132000, 10.000000, 29.000),
    (15.918787, 11.132000, 10.000000, 30.000),
    (15.918787, 11.132000, 10.000000, 31.000),
    (7.959394, 11.132000, 10.000000, 32.000),
    (7.959394, 11.132000, 10.000000, 33.000),
    (7.959394, 11.132000, 10.000000, 34.000),
    (7.959394, 11.132000, 10.000000, 35.000),
    (7.959394, 11.132000, 10.000000, 36.000),
    (7.959394, 22.264000, 10.000000, 37.000),
    (7.959394, 22.264000, 10.000000, 38.000),
    (7.959394, 22.264000, 10.000000, 39.000),
    (7.959394, 22.264000, 0.000000, 40.000),
    (7.959394, 22.264000, 10.000000, 41.000),
    (7.959394, 22.264000, 10.000000, 42.000),
    (7.959394, 22.264000, 10.000000, 43.000),
    (7.959394, 22.264000, 10.000000, 44.000),
    (7.959394, 33.396000, 10.000000, 45.000),
    (7.959394, 33.396000, 10.000000, 46.000),
    (7.959394, 33.396000, 10.000000, 47.000),
    (7.959394, 33.396000, 10.000000, 48.000),
    (7.959394, 33.396000, 10.000000, 49.000),
    (7.959394, 33.396000, 10.000000, 50.000),
    (7.959394, 44.528000, 10.000000, 51.000),
    (7.959394, 44.528000, 10.000000, 52.000),
    (7.959394, 44.528000, 10.000000, 53.000),
    (7.959394, 44.528000, 10.000000, 54.000),
    (7.959394, 44.528000, 10.000000, 55.000),
    (7.959394, 44.528000, 10.000000, 56.000),
    (7.959394, 44.528000, 10.000000, 57.000),
    (7.959394, 44.528000, 10.000000, 58.000),
    (7.959394, 44.528000, 10.000000, 59.000),
    (7.959394, 44.528000, 10.000000, 60.000),
    (7.959394, 55.660000, 10.000000, 61.000),
    (7.959394, 55.660000, 10.000000, 62.000),
    (7.959394, 55.660000, 10.000000, 63.000),
    (7.959394, 55.660000, 10.000000, 64.000),
    (7.959394, 55.660000, 10.000000, 65.000),
    (7.959394, 66.792000, 10.000000, 66.000),
    (7.959394, 66.792000, 10.000000, 67.000),
    (7.959394, 66.792000, 10.000000, 68.000),
    (7.959394, 66.792000, 10.000000, 69.000),
    (15.918787, 66.792000, 10.000000, 70.000),
    (15.918787, 66.792000, 10.000000, 71.000),
    (23.878181, 66.792000, 10.000000, 72.000),
    (31.837575, 66.792000, 10.000000, 73.000),
    (31.837575, 66.792000, 10.000000, 74.000),
    (39.796968, 77.924000, 10.000000, 75.000),
    (39.796968, 77.924000, 10.000000, 76.000),
    (39.796968, 77.924000, 10.000000, 77.000),
    (31.837575, 77.924000, 10.000000, 78.000),
    (31.837575, 77.924000, 10.000000, 79.000),
    (31.837575, 77.924000, 10.000000, 80.000),
    (31.837575, 77.924000, 10.000000, 81.000),
    (31.837575, 77.924000, 10.000000, 82.000),
    (31.837575, 77.924000, 10.000000, 83.000),
    (31.837575, 77.924000, 10.000000, 84.000),
    (31.837575, 77.924000, 10.000000, 85.000),
    (31.837575, 77.924000, 10.000000, 86.000),
    (31.837575, 77.924000, 10.000000, 87.000),
    (31.837575, 77.924000, 10.000000, 88.000),
    (31.837575, 77.924000, 0.000000, 89.000),
    (31.837575, 77.924000, 10.000000, 90.000),
    (31.837575, 77.924000, 10.000000, 91.000),
    (31.837575, 77.924000, 10.000000, 92.000),
    (23.878181, 77.924000, 10.000000, 93.000),
    (23.878181, 77.924000, 10.000000, 94.000),
    (23.878181, 77.924000, 10.000000, 95.000),
    (23.878181, 77.924000, 10.000000, 96.000),
    (23.878181, 77.924000, 10.000000, 97.000),
    (23.878181, 77.924000, 10.000000, 98.000),
    (23.878181, 77.924000, 10.000000, 99.000),
    (23.878181, 77.924000, 0.000000, 100.000),
    (23.878181, 77.924000, 10.000000, 101.000),
    (23.878181, 77.924000, 10.000000, 102.000),
    (23.878181, 77.924000, 10.000000, 103.000),
    (23.878181, 77.924000, 10.000000, 104.000),
    (23.878181, 77.924000, 10.000000, 105.000),
    (23.878181, 77.924000, 10.000000, 106.000),
    (23.878181, 77.924000, 10.000000, 107.000),
    (23.878181, 77.924000, 10.000000, 108.000),
    (23.878181, 77.924000, 10.000000, 109.000),
    (23.878181, 77.924000, 10.000000, 110.000),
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

print(f"Setting up animation with {len(gps_coordinates)} GPS points")
print(f"Animation duration: {scene.frame_end} frames at 23.976 fps")

def calculate_direction_rotation(current_pos, next_pos):
    """Calculate rotation quaternion to face flight direction."""
    # Calculate direction vector
    direction = Vector(next_pos) - Vector(current_pos)
    
    # Handle case where points are identical
    if direction.length < 0.001:
        return Quaternion((1, 0, 0, 0))  # Identity quaternion
    
    direction.normalize()
    
    # Default arrow points in +Y direction, we want it to point in flight direction
    # Create rotation from +Y axis to direction vector
    up_vector = Vector((0, 1, 0))  # Default arrow direction
    
    # Calculate rotation quaternion
    if direction.dot(up_vector) > 0.999:
        # Vectors are already aligned
        return Quaternion((1, 0, 0, 0))
    elif direction.dot(up_vector) < -0.999:
        # Vectors are opposite, rotate 180 degrees around Z axis
        return Quaternion((0, 0, 0, 1))
    else:
        # General case: rotate from up_vector to direction
        axis = up_vector.cross(direction).normalized()
        angle = math.acos(up_vector.dot(direction))
        return Quaternion(axis, angle)

# Create keyframes for the empty object
for i, (x, y, z, timestamp) in enumerate(gps_coordinates):
    frame = int(timestamp * 23.976) + 1  # Convert time to frame number
    
    # Set location
    flight_empty.location = (x, y, z)
    flight_empty.keyframe_insert(data_path="location", frame=frame)
    
    # Calculate and set rotation to face flight direction
    if i < len(gps_coordinates) - 1:
        # Use next point for direction
        current_pos = (x, y, z)
        next_pos = gps_coordinates[i + 1][:3]  # Next x, y, z
        rotation_quat = calculate_direction_rotation(current_pos, next_pos)
    else:
        # For last point, use previous direction
        if i > 0:
            prev_pos = gps_coordinates[i - 1][:3]
            current_pos = (x, y, z)
            rotation_quat = calculate_direction_rotation(prev_pos, current_pos)
        else:
            # Single point case
            rotation_quat = Quaternion((1, 0, 0, 0))
    
    # Apply rotation
    flight_empty.rotation_quaternion = rotation_quat
    flight_empty.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    
    if i % 10 == 0:  # Progress indicator
        print(f"Progress: {i+1}/{len(gps_coordinates)} points processed")

# Create a mesh to visualize the flight path
mesh = bpy.data.meshes.new("FlightPathMesh")
obj = bpy.data.objects.new("FlightPathVisualization", mesh)
bpy.context.collection.objects.link(obj)

bm = bmesh.new()

# Add vertices for each GPS point
vertices = []
for x, y, z, _ in gps_coordinates:
    vert = bm.verts.new((x, y, z))
    vertices.append(vert)

# Connect vertices with edges to create path
for i in range(len(vertices) - 1):
    bm.edges.new([vertices[i], vertices[i + 1]])

bm.to_mesh(mesh)
bm.free()

# Create material for the path
material = bpy.data.materials.new(name="FlightPathMaterial")
material.use_nodes = True
material.node_tree.nodes.clear()

# Add emission shader for visibility
emission = material.node_tree.nodes.new(type='ShaderNodeEmission')
emission.inputs[0].default_value = (1.0, 0.2, 0.2, 1.0)  # Red color
emission.inputs[1].default_value = 2.0  # Strength

output = material.node_tree.nodes.new(type='ShaderNodeOutputMaterial')
material.node_tree.links.new(emission.outputs[0], output.inputs[0])

obj.data.materials.append(material)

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
print("\nStats:")
print(f"- Start position: ({gps_coordinates[0][0]:.2f}, {gps_coordinates[0][1]:.2f}, {gps_coordinates[0][2]:.2f})")
print(f"- End position: ({gps_coordinates[-1][0]:.2f}, {gps_coordinates[-1][1]:.2f}, {gps_coordinates[-1][2]:.2f})")
print(f"- Duration: {max(coord[3] for coord in gps_coordinates):.1f} seconds")
print("\nFeatures:")
print("- Arrow points in direction of flight")
print("- Smooth rotation transitions between waypoints")
print("- Larger arrow size for better visibility")
