import bpy

# Validation results will be printed to the console
results = []

# 1. Check for 'FlightPath' empty object
flight_empty = bpy.data.objects.get('FlightPath')
if flight_empty and flight_empty.type == 'EMPTY':
    results.append("PASS: 'FlightPath' empty object exists.")
else:
    results.append("FAIL: 'FlightPath' empty object not found or wrong type.")

# 2. Check for camera parented to 'FlightPath' and Track To constraint
def camera_valid():
    for obj in bpy.data.objects:
        if obj.type == 'CAMERA' and obj.parent == flight_empty:
            for c in obj.constraints:
                if c.type == 'TRACK_TO' and c.target == flight_empty:
                    return True
    return False

if camera_valid():
    results.append("PASS: Camera is parented to 'FlightPath' and tracks it.")
else:
    results.append("FAIL: Camera parenting or tracking constraint missing.")

# 3. Check for 'FlightPathVisualization' mesh with material
vis_obj = bpy.data.objects.get('FlightPathVisualization')
if vis_obj and vis_obj.type == 'MESH':
    if vis_obj.data.materials and vis_obj.data.materials[0].name == 'FlightPathMaterial':
        results.append("PASS: 'FlightPathVisualization' mesh with correct material found.")
    else:
        results.append("FAIL: 'FlightPathVisualization' mesh missing correct material.")
else:
    results.append("FAIL: 'FlightPathVisualization' mesh not found.")

# 4. Check number of keyframes on 'FlightPath' matches number of GPS points
if flight_empty:
    loc_keys = len(flight_empty.animation_data.action.fcurves.find('location', index=0).keyframe_points) if flight_empty.animation_data else 0
    rot_keys = len(flight_empty.animation_data.action.fcurves.find('rotation_quaternion', index=0).keyframe_points) if flight_empty.animation_data else 0
    results.append(f"INFO: 'FlightPath' has {loc_keys} location keyframes and {rot_keys} rotation keyframes.")
else:
    results.append("INFO: Cannot check keyframes, 'FlightPath' missing.")

print("\n--- Blender Scene Validation Results ---")
for r in results:
    print(r)
print("--- End of Validation ---\n")
