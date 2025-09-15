"""
compile.py

This script will:
1. Parse the SRT file for GPS flight path.
2. Generate a geo-referenced OSM map image and world file for BlenderGIS.
3. Convert GPS flight path to projected coordinates matching the map.
4. Output a CSV or JSON with projected flight path for Blender import.
"""
import re
import sys
import csv
from staticmap import StaticMap, CircleMarker
from PIL import Image
import pyproj
import shapefile

"""
Blender script: compile.py

Place this script in Blender's Text Editor and run it. It will:
- Parse DJI_0010.SRT for GPS and altitude
- Create a geo-referenced image plane from output_map.png and output_map.pgw
- Build a 3D flight path curve
- Create and animate a camera along the path
"""
# type: ignore
import bpy
import csv
import os
import re

# --- CONFIG ---
SRT_FILE = 'DJI_0010.SRT'
MAP_IMAGE = 'output_map.png'
WORLD_FILE = 'output_map.pgw'
IMG_SIZE = 1024
ZOOM = 17

# --- 1. Parse SRT for GPS ---
def parse_gps_from_srt(srt_path):
    gps_coords = []
    gps_pattern = re.compile(r"GPS\((-?\d+\.\d+),(-?\d+\.\d+),(\d+)\)")
    with open(srt_path, 'r') as f:
        for line in f:
            match = gps_pattern.search(line)
            if match:
                lon, lat, alt = float(match.group(1)), float(match.group(2)), float(match.group(3))
                gps_coords.append((lon, lat, alt))
    return gps_coords

# --- 2. Read world file for geo-referencing ---
def read_world_file(world_path):
    with open(world_path, 'r') as f:
        lines = [float(line.strip()) for line in f.readlines()]
    pixel_size_x, rot1, rot2, pixel_size_y, upper_left_x, upper_left_y = lines
    return pixel_size_x, pixel_size_y, upper_left_x, upper_left_y

# --- 3. Convert GPS to local XY (Web Mercator, simple affine) ---
def gps_to_local(coords, px, py, ulx, uly):
    # Map lon/lat to Blender XY using world file affine transform
    local_coords = []
    for lon, lat, alt in coords:
        x = (lon - ulx) / px
        y = (lat - uly) / py
        local_coords.append((x, y, alt))
    return local_coords

# --- 4. Create image plane ---
def create_image_plane(image_path, px, py, ulx, uly, img_size=IMG_SIZE):
    bpy.ops.mesh.primitive_plane_add(size=1)
    plane = bpy.context.active_object
    plane.name = "GeoMap"
    # Scale to match geo extent
    plane.scale.x = abs(px * img_size / 2)
    plane.scale.y = abs(py * img_size / 2)
    # Center
    center_x = ulx + (px * img_size / 2)
    center_y = uly + (py * img_size / 2)
    plane.location.x = center_x
    plane.location.y = center_y
    plane.location.z = 0
    # Add image texture
    mat = bpy.data.materials.new(name="GeoMapMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    tex_image = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex_image.image = bpy.data.images.load(os.path.abspath(image_path))
    mat.node_tree.links.new(bsdf.inputs['Base Color'], tex_image.outputs['Color'])
    plane.data.materials.append(mat)
    return plane

# --- 5. Create 3D flight path curve ---
def create_flight_path_curve(local_coords):
    curve_data = bpy.data.curves.new('FlightPath', type='CURVE')
    curve_data.dimensions = '3D'
    polyline = curve_data.splines.new('POLY')
    polyline.points.add(len(local_coords)-1)
    for i, pt in enumerate(local_coords):
        polyline.points[i].co = (pt[0], pt[1], pt[2], 1)
    curve_obj = bpy.data.objects.new('FlightPath', curve_data)
    bpy.context.collection.objects.link(curve_obj)
    return curve_obj

# --- 6. Create and animate camera ---
def create_animated_camera(curve_obj, frame_start=1):
    cam_data = bpy.data.cameras.new('DroneCam')
    cam_obj = bpy.data.objects.new('DroneCam', cam_data)
    bpy.context.collection.objects.link(cam_obj)
    # Add follow path constraint
    follow = cam_obj.constraints.new('FOLLOW_PATH')
    follow.target = curve_obj
    follow.use_curve_follow = True
    # Animate along path
    curve_obj.data.path_duration = len(curve_obj.data.splines[0].points)
    bpy.context.view_layer.objects.active = curve_obj
    bpy.ops.object.select_all(action='DESELECT')
    curve_obj.select_set(True)
    bpy.ops.object.convert(target='CURVE')
    bpy.context.view_layer.objects.active = cam_obj
    bpy.ops.object.select_all(action='DESELECT')
    cam_obj.select_set(True)
    bpy.ops.object.constraint_add(type='FOLLOW_PATH')
    cam_obj.constraints['Follow Path'].target = curve_obj
    bpy.ops.object.select_all(action='DESELECT')
    cam_obj.select_set(True)
    bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
    # Insert keyframes
    cam_obj.constraints['Follow Path'].offset_factor = 0.0
    cam_obj.keyframe_insert(data_path='constraints["Follow Path"].offset_factor', frame=frame_start)
    cam_obj.constraints['Follow Path'].offset_factor = 1.0
    cam_obj.keyframe_insert(data_path='constraints["Follow Path"].offset_factor', frame=frame_start + curve_obj.data.path_duration)
    return cam_obj

# --- MAIN ---
def main():
    coords = parse_gps_from_srt(SRT_FILE)
    px, py, ulx, uly = read_world_file(WORLD_FILE)
    local_coords = gps_to_local(coords, px, py, ulx, uly)
    create_image_plane(MAP_IMAGE, px, py, ulx, uly)
    curve_obj = create_flight_path_curve(local_coords)
    create_animated_camera(curve_obj)

main()
