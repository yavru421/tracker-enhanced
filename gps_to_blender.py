#!/usr/bin/env python3
"""
GPS to Blender Animation Tool

This script extracts GPS data from DJI SRT files and creates Blender keyframe animation
for an empty object following the flight path.

Requirements:
- Python 3.6+
- Blender (for running the generated script)
- exiftool (optional, for MP4 metadata extraction)

Usage:
    python gps_to_blender.py --srt DJI_0010.SRT --mp4 DJI_0010.    print("\n=== Complete ===")
    print(f"Run the generated script in Blender: {args.output}")
    print("The script will create:")
    print("- Arrow empty object 'FlightPath' with directional animation")
    print("- Arrow automatically rotates to face flight direction")
    print("- Visual path mesh 'FlightPathVisualization'")
    print("- Material for path visualization")output flight_path.py
"""

import re
import argparse
import subprocess
import json
import math
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Tuple, Dict, Optional


class GPSPoint:
    """Represents a GPS coordinate with timestamp."""

    def __init__(self, longitude: float, latitude: float, altitude: float, timestamp: float):
        self.longitude = longitude
        self.latitude = latitude
        self.altitude = altitude
        self.timestamp = timestamp  # Time in seconds from start

    def __repr__(self):
        return f"GPSPoint(lon={self.longitude}, lat={self.latitude}, alt={self.altitude}, t={self.timestamp})"


class SRTParser:
    """Parser for DJI SRT subtitle files containing GPS data."""

    def __init__(self, srt_file: str):
        self.srt_file = Path(srt_file)
        self.gps_points: List[GPSPoint] = []

    def parse(self) -> List[GPSPoint]:
        """Parse the SRT file and extract GPS coordinates."""
        with open(self.srt_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Split into subtitle blocks
        blocks = content.strip().split('\n\n')

        for block in blocks:
            lines = block.strip().split('\n')
            if len(lines) >= 3:
                # Parse timestamp from subtitle timing
                timing_line = lines[1]
                timestamp = self._parse_timestamp(timing_line)

                # Parse GPS data from subtitle text
                for line in lines[2:]:
                    gps_match = re.search(r'GPS\(([^,]+),([^,]+),([^)]+)\)', line)
                    if gps_match:
                        longitude = float(gps_match.group(1))
                        latitude = float(gps_match.group(2))
                        altitude = float(gps_match.group(3))

                        gps_point = GPSPoint(longitude, latitude, altitude, timestamp)
                        self.gps_points.append(gps_point)
                        break

        return self.gps_points

    def _parse_timestamp(self, timing_line: str) -> float:
        """Parse timestamp from SRT timing format (HH:MM:SS,mmm)."""
        # Extract start time from "00:00:01,000 --> 00:00:02,000"
        start_time = timing_line.split(' --> ')[0]

        # Parse HH:MM:SS,mmm format
        time_parts = start_time.split(':')
        hours = int(time_parts[0])
        minutes = int(time_parts[1])
        seconds_parts = time_parts[2].split(',')
        seconds = int(seconds_parts[0])
        milliseconds = int(seconds_parts[1])

        # Convert to total seconds
        total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
        return total_seconds


class MP4MetadataExtractor:
    """Extract metadata from MP4 files using exiftool."""

    def __init__(self, mp4_file: str):
        self.mp4_file = Path(mp4_file)

    def extract_metadata(self) -> Dict:
        """Extract metadata using exiftool if available."""
        try:
            # Try to run exiftool
            result = subprocess.run(
                ['exiftool', '-json', str(self.mp4_file)],
                capture_output=True,
                text=True,
                check=True
            )

            metadata = json.loads(result.stdout)[0]
            return metadata

        except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
            print("Warning: Could not extract metadata with exiftool. Continuing without MP4 metadata.")
            return {}

    def get_video_info(self) -> Dict:
        """Get basic video information."""
        metadata = self.extract_metadata()

        info = {
            'duration': metadata.get('Duration', 'Unknown'),
            'frame_rate': metadata.get('VideoFrameRate', 24),  # Default to 24fps
            'resolution': f"{metadata.get('ImageWidth', '?')}x{metadata.get('ImageHeight', '?')}",
            'create_date': metadata.get('CreateDate', 'Unknown')
        }

        return info


class CoordinateConverter:
    """Convert GPS coordinates to Blender coordinate system."""

    def __init__(self, gps_points: List[GPSPoint], scale_factor: float = 1000.0):
        self.gps_points = gps_points
        self.scale_factor = scale_factor
        self.origin_point = None

        if gps_points:
            # Use first point as origin
            self.origin_point = gps_points[0]

    def to_blender_coordinates(self) -> List[Tuple[float, float, float, float]]:
        """
        Convert GPS coordinates to Blender coordinate system.
        Returns list of (x, y, z, timestamp) tuples.

        GPS to Blender mapping:
        - Longitude (East/West) -> X axis
        - Latitude (North/South) -> Y axis
        - Altitude (Up/Down) -> Z axis
        """
        if not self.origin_point:
            return []

        blender_coords = []

        for point in self.gps_points:
            # Calculate relative position from origin
            delta_lon = point.longitude - self.origin_point.longitude
            delta_lat = point.latitude - self.origin_point.latitude
            delta_alt = point.altitude - self.origin_point.altitude

            # Convert to approximate meters using simple projection
            # (This is approximate and works for small areas)
            x = delta_lon * 111320 * math.cos(math.radians(self.origin_point.latitude))
            y = delta_lat * 111320
            z = delta_alt

            # Apply scaling factor
            x *= self.scale_factor / 1000.0  # Convert to km then scale
            y *= self.scale_factor / 1000.0
            z *= self.scale_factor / 100.0   # Different scale for altitude

            blender_coords.append((x, y, z, point.timestamp))

        return blender_coords


class BlenderScriptGenerator:
    """Generate Blender Python script for GPS animation."""

    def __init__(self, blender_coords: List[Tuple[float, float, float, float]],
                 frame_rate: float = 24.0):
        self.blender_coords = blender_coords
        self.frame_rate = frame_rate

    def generate_script(self, output_file: str):
        """Generate Blender Python script."""
        script_content = self._create_blender_script()

        with open(output_file, 'w') as f:
            f.write(script_content)

        print(f"Blender script generated: {output_file}")

    def _create_blender_script(self) -> str:
        """Create the Blender Python script content with camera parenting and tracking."""
        coords_lines = []
        for x, y, z, t in self.blender_coords:
            coords_lines.append(f"    ({x:.6f}, {y:.6f}, {z:.6f}, {t:.3f}),")
        coords_str = "[\n" + "\n".join(coords_lines) + "\n]"

        script = f'''import bpy\nimport bmesh\nfrom mathutils import Vector, Quaternion\nimport math\n\n# Clear existing mesh objects\nbpy.ops.object.select_all(action='SELECT')\nbpy.ops.object.delete(use_global=False)\n\n# GPS coordinate data (x, y, z, timestamp)\ngps_coordinates = {coords_str}\n\n# Create arrow empty object for flight path\nbpy.ops.object.empty_add(type='SINGLE_ARROW', location=(0, 0, 0))\nflight_empty = bpy.context.active_object\nflight_empty.name = "FlightPath"\nflight_empty.empty_display_size = 2.0  # Make arrow more visible\n\n# Set frame rate\nscene = bpy.context.scene\nscene.frame_set(1)\nscene.frame_end = int(max(coord[3] for coord in gps_coordinates) * {self.frame_rate}) + 10\nscene.render.fps = int({self.frame_rate})\n\nprint(f"Setting up animation with {{len(gps_coordinates)}} GPS points")\nprint(f"Animation duration: {{scene.frame_end}} frames at {self.frame_rate} fps")\n\ndef calculate_direction_rotation(current_pos, next_pos):\n    direction = Vector(next_pos) - Vector(current_pos)\n    if direction.length < 0.001:\n        return Quaternion((1, 0, 0, 0))\n    direction.normalize()\n    up_vector = Vector((0, 1, 0))\n    if direction.dot(up_vector) > 0.999:\n        return Quaternion((1, 0, 0, 0))\n    elif direction.dot(up_vector) < -0.999:\n        return Quaternion((0, 0, 0, 1))\n    else:\n        axis = up_vector.cross(direction).normalized()\n        angle = math.acos(up_vector.dot(direction))\n        return Quaternion(axis, angle)\n\n# Create keyframes for the empty object\nfor i, (x, y, z, timestamp) in enumerate(gps_coordinates):\n    frame = int(timestamp * {self.frame_rate}) + 1\n    flight_empty.location = (x, y, z)\n    flight_empty.keyframe_insert(data_path="location", frame=frame)\n    if i < len(gps_coordinates) - 1:\n        current_pos = (x, y, z)\n        next_pos = gps_coordinates[i + 1][:3]\n        rotation_quat = calculate_direction_rotation(current_pos, next_pos)\n    else:\n        if i > 0:\n            prev_pos = gps_coordinates[i - 1][:3]\n            current_pos = (x, y, z)\n            rotation_quat = calculate_direction_rotation(prev_pos, current_pos)\n        else:\n            rotation_quat = Quaternion((1, 0, 0, 0))\n    flight_empty.rotation_quaternion = rotation_quat\n    flight_empty.keyframe_insert(data_path="rotation_quaternion", frame=frame)\n    if i % 10 == 0:\n        print(f"Progress: {{i+1}}/{{len(gps_coordinates)}} points processed")\n\n# Create a mesh to visualize the flight path\nmesh = bpy.data.meshes.new("FlightPathMesh")\nobj = bpy.data.objects.new("FlightPathVisualization", mesh)\nbpy.context.collection.objects.link(obj)\n\nbm = bmesh.new()\nvertices = []\nfor x, y, z, _ in gps_coordinates:\n    vert = bm.verts.new((x, y, z))\n    vertices.append(vert)\nfor i in range(len(vertices) - 1):\n    bm.edges.new([vertices[i], vertices[i + 1]])\nbm.to_mesh(mesh)\nbm.free()\n\n# Create material for the path\nmaterial = bpy.data.materials.new(name="FlightPathMaterial")\nmaterial.use_nodes = True\nmaterial.node_tree.nodes.clear()\nemission = material.node_tree.nodes.new(type='ShaderNodeEmission')\nemission.inputs[0].default_value = (1.0, 0.2, 0.2, 1.0)\nemission.inputs[1].default_value = 2.0\noutput = material.node_tree.nodes.new(type='ShaderNodeOutputMaterial')\nmaterial.node_tree.links.new(emission.outputs[0], output.inputs[0])\nobj.data.materials.append(material)\n\n# Camera parenting and tracking\ncamera = None\nfor obj in bpy.data.objects:\n    if obj.type == 'CAMERA':\n        camera = obj\n        break\nif camera is None:\n    bpy.ops.object.camera_add(location=(0, -20, 10))\n    camera = bpy.context.active_object\ncamera.parent = flight_empty\ncamera.location = (0, -20, 10)\ntrack = camera.constraints.new(type='TRACK_TO')\ntrack.target = flight_empty\ntrack.track_axis = 'TRACK_NEGATIVE_Z'\ntrack.up_axis = 'UP_Y'\n\nprint("Camera parented to FlightPath and tracking it.")\n\n# Set viewport shading to Material Preview or Rendered for better visibility\nfor area in bpy.context.screen.areas:\n    if area.type == 'VIEW_3D':\n        for space in area.spaces:\n            if space.type == 'VIEW_3D':\n                space.shading.type = 'MATERIAL'\n\nprint("Flight path animation setup complete!")\nprint(f"Arrow empty object 'FlightPath' created with {{len(gps_coordinates)}} keyframes")\nprint("Arrow automatically rotates to face flight direction")\nprint("Red path visualization added to scene")\nprint("\nStats:")\nprint(f"- Start position: ({{gps_coordinates[0][0]:.2f}}, {{gps_coordinates[0][1]:.2f}}, {{gps_coordinates[0][2]:.2f}})")\nprint(f"- End position: ({{gps_coordinates[-1][0]:.2f}}, {{gps_coordinates[-1][1]:.2f}}, {{gps_coordinates[-1][2]:.2f}})")\nprint(f"- Duration: {{max(coord[3] for coord in gps_coordinates):.1f}} seconds")\nprint("\nFeatures:")\nprint("- Arrow points in direction of flight")\nprint("- Smooth rotation transitions between waypoints")\nprint("- Larger arrow size for better visibility")\nprint("- Camera follows and tracks the animated path")\n'''
        return script


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description="Convert GPS data from SRT and MP4 to Blender animation")
    parser.add_argument("--srt", required=True, help="Path to SRT file")
    parser.add_argument("--mp4", required=True, help="Path to MP4 file")
    parser.add_argument("--output", default="flight_animation.py", help="Output Blender script file")
    parser.add_argument("--scale", type=float, default=1000.0, help="Scaling factor for coordinates")
    parser.add_argument("--fps", type=float, default=24.0, help="Animation frame rate")

    args = parser.parse_args()

    print("=== GPS to Blender Animation Converter ===")
    print(f"SRT file: {args.srt}")
    print(f"MP4 file: {args.mp4}")
    print(f"Output: {args.output}")
    print()

    # Parse SRT file
    print("Parsing SRT file...")
    srt_parser = SRTParser(args.srt)
    gps_points = srt_parser.parse()
    print(f"Found {len(gps_points)} GPS points")

    if not gps_points:
        print("Error: No GPS points found in SRT file")
        return

    # Extract MP4 metadata
    print("\\nExtracting MP4 metadata...")
    mp4_extractor = MP4MetadataExtractor(args.mp4)
    video_info = mp4_extractor.get_video_info()
    print(f"Video info: {video_info}")

    # Use video frame rate if available
    if 'frame_rate' in video_info and video_info['frame_rate']:
        args.fps = float(video_info['frame_rate'])

    # Convert coordinates
    print(f"\\nConverting coordinates (scale factor: {args.scale})...")
    converter = CoordinateConverter(gps_points, args.scale)
    blender_coords = converter.to_blender_coordinates()

    if blender_coords:
        print(f"Converted {len(blender_coords)} coordinates")
        print(f"Path bounds:")
        print(f"  X: {min(c[0] for c in blender_coords):.2f} to {max(c[0] for c in blender_coords):.2f}")
        print(f"  Y: {min(c[1] for c in blender_coords):.2f} to {max(c[1] for c in blender_coords):.2f}")
        print(f"  Z: {min(c[2] for c in blender_coords):.2f} to {max(c[2] for c in blender_coords):.2f}")

    # Generate Blender script
    print(f"\\nGenerating Blender script at {args.fps} fps...")
    generator = BlenderScriptGenerator(blender_coords, args.fps)
    generator.generate_script(args.output)

    print("\\n=== Complete ===")
    print(f"Run the generated script in Blender: {args.output}")
    print("The script will create:")
    print("- Arrow empty object 'FlightPath' with directional animation")
    print("- Arrow automatically rotates to face flight direction")
    print("- Visual path mesh 'FlightPathVisualization'")
    print("- Material for path visualization")


if __name__ == "__main__":
    main()
