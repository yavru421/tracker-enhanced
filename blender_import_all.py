"""
blender_import_all.py

This script is meant to be run inside Blender (or via command line with blender --background --python blender_import_all.py)
It will:
- Import the geo-referenced map image as an image plane using the world file
- Import the 3D flight path from the CSV as a curve
- Optionally, animate a camera along the path (if desired)
"""
import bpy
import csv
import os

# --- CONFIG ---
MAP_IMAGE = 'output_map.png'
WORLD_FILE = 'output_map.pgw'
FLIGHT_PATH_CSV = 'flight_path_projected.csv'

# --- 1. Import map image as plane ---
def import_image_plane(image_path):
    # Requires 'Import Images as Planes' add-on enabled
    bpy.ops.import_image.to_plane(files=[{"name": os.path.basename(image_path)}], directory=os.path.dirname(image_path))
    plane = bpy.context.selected_objects[0]
    plane.name = "GeoMap"
    return plane

# --- 2. Read world file for geo-referencing ---
def read_world_file(world_path):
    with open(world_path, 'r') as f:
        lines = [float(line.strip()) for line in f.readlines()]
    pixel_size_x, rot1, rot2, pixel_size_y, upper_left_x, upper_left_y = lines
    return pixel_size_x, pixel_size_y, upper_left_x, upper_left_y

# --- 3. Position and scale image plane ---
def geo_reference_plane(plane, pixel_size_x, pixel_size_y, upper_left_x, upper_left_y, img_size=1024):
    # Set scale
    plane.scale.x = abs(pixel_size_x * img_size / 2)
    plane.scale.y = abs(pixel_size_y * img_size / 2)
    # Set location (centered)
    center_x = upper_left_x + (pixel_size_x * img_size / 2)
    center_y = upper_left_y + (pixel_size_y * img_size / 2)
    plane.location.x = center_x
    plane.location.y = center_y
    plane.location.z = 0

# --- 4. Import flight path as curve ---
def import_flight_path(csv_path):
    points = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            x, y, z = float(row['x']), float(row['y']), float(row['alt'])
            points.append((x, y, z))
    # Create curve
    curve_data = bpy.data.curves.new('FlightPath', type='CURVE')
    curve_data.dimensions = '3D'
    polyline = curve_data.splines.new('POLY')
    polyline.points.add(len(points)-1)
    for i, pt in enumerate(points):
        polyline.points[i].co = (pt[0], pt[1], pt[2], 1)
    curve_obj = bpy.data.objects.new('FlightPath', curve_data)
    bpy.context.collection.objects.link(curve_obj)
    return curve_obj

# --- MAIN ---
def main():
    # Import map image
    plane = import_image_plane(MAP_IMAGE)
    px, py, ulx, uly = read_world_file(WORLD_FILE)
    geo_reference_plane(plane, px, py, ulx, uly)
    # Import flight path
    import_flight_path(FLIGHT_PATH_CSV)

if __name__ == "__main__":
    main()
