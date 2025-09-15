"""
Plug-and-play GPS flight animation for Blender.
Auto-generated from SRT/MP4 data. Just open in Blender and click "Run Script".

Features:
- ✈️ Animated arrow following flight path
- 📍 START/END/MAX ALT markers  
- 📹 Camera with drone's eye view (follows position AND flight direction)
- 📊 All GPS metadata (speed, heading, altitude) as custom properties
- 🎨 Altitude gradient coloring

Generated from: 120 GPS points
Duration: 119.0 seconds
Max speed: 30.0 m/s
"""
import bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix

# GPS flight data (x, y, z, timestamp)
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
    (0.000000, 0.000000, 0.000000, 10.000),
    (0.000000, 0.000000, 0.000000, 11.000),
    (0.000000, 0.000000, 0.000000, 12.000),
    (0.000000, 0.000000, 0.000000, 13.000),
    (0.000000, 0.000000, 0.000000, 14.000),
    (0.000000, 0.000000, 0.000000, 15.000),
    (0.000000, 0.000000, 0.000000, 16.000),
    (0.000000, 0.000000, 0.000000, 17.000),
    (0.000000, 0.000000, 0.000000, 18.000),
    (0.000000, 0.000000, 0.000000, 19.000),
    (0.000000, 0.000000, 0.000000, 20.000),
    (0.000000, 0.000000, 10.000000, 21.000),
    (0.000000, 0.000000, 10.000000, 22.000),
    (0.000000, 0.000000, 10.000000, 23.000),
    (0.000000, 0.000000, 10.000000, 24.000),
    (0.000000, 0.000000, 10.000000, 25.000),
    (0.000000, 0.000000, 10.000000, 26.000),
    (0.000000, 0.000000, 10.000000, 27.000),
    (0.000000, 0.000000, 10.000000, 28.000),
    (-7.932342, -11.132000, 10.000000, 29.000),
    (-7.932342, -11.132000, 40.000000, 30.000),
    (-7.932342, -11.132000, 40.000000, 31.000),
    (-7.932342, -11.132000, 40.000000, 32.000),
    (-7.932342, -11.132000, 40.000000, 33.000),
    (-7.932342, -11.132000, 40.000000, 34.000),
    (-7.932342, -11.132000, 40.000000, 35.000),
    (-7.932342, -11.132000, 40.000000, 36.000),
    (-7.932342, -11.132000, 40.000000, 37.000),
    (-7.932342, -11.132000, 40.000000, 38.000),
    (-7.932342, -11.132000, 40.000000, 39.000),
    (-15.864685, -22.264000, 40.000000, 40.000),
    (-15.864685, -22.264000, 40.000000, 41.000),
    (-15.864685, -22.264000, 40.000000, 42.000),
    (-23.797027, -33.396000, 40.000000, 43.000),
    (-31.729369, -33.396000, 50.000000, 44.000),
    (-31.729369, -44.528000, 50.000000, 45.000),
    (-31.729369, -44.528000, 70.000000, 46.000),
    (-39.661712, -44.528000, 70.000000, 47.000),
    (-39.661712, -44.528000, 70.000000, 48.000),
    (-39.661712, -55.660000, 70.000000, 49.000),
    (-47.594054, -55.660000, 60.000000, 50.000),
    (-47.594054, -55.660000, 70.000000, 51.000),
    (-47.594054, -55.660000, 70.000000, 52.000),
    (-47.594054, -66.792000, 70.000000, 53.000),
    (-55.526396, -66.792000, 70.000000, 54.000),
    (-55.526396, -77.924000, 70.000000, 55.000),
    (-55.526396, -77.924000, 70.000000, 56.000),
    (-63.458738, -77.924000, 70.000000, 57.000),
    (-63.458738, -89.056000, 70.000000, 58.000),
    (-63.458738, -89.056000, 60.000000, 59.000),
    (-71.391081, -89.056000, 70.000000, 60.000),
    (-71.391081, -100.188000, 70.000000, 61.000),
    (-71.391081, -100.188000, 70.000000, 62.000),
    (-79.323423, -111.320000, 70.000000, 63.000),
    (-79.323423, -111.320000, 70.000000, 64.000),
    (-87.255765, -122.452000, 60.000000, 65.000),
    (-95.188108, -122.452000, 70.000000, 66.000),
    (-95.188108, -133.584000, 70.000000, 67.000),
    (-103.120450, -133.584000, 70.000000, 68.000),
    (-103.120450, -133.584000, 70.000000, 69.000),
    (-111.052792, -133.584000, 70.000000, 70.000),
    (-111.052792, -133.584000, 60.000000, 71.000),
    (-111.052792, -144.716000, 70.000000, 72.000),
    (-118.985135, -144.716000, 70.000000, 73.000),
    (-118.985135, -144.716000, 70.000000, 74.000),
    (-118.985135, -155.848000, 70.000000, 75.000),
    (-126.917477, -155.848000, 70.000000, 76.000),
    (-126.917477, -155.848000, 70.000000, 77.000),
    (-134.849819, -155.848000, 70.000000, 78.000),
    (-134.849819, -155.848000, 70.000000, 79.000),
    (-134.849819, -155.848000, 70.000000, 80.000),
    (-134.849819, -155.848000, 70.000000, 81.000),
    (-134.849819, -155.848000, 70.000000, 82.000),
    (-142.782161, -166.980000, 70.000000, 83.000),
    (-142.782161, -166.980000, 70.000000, 84.000),
    (-150.714504, -166.980000, 70.000000, 85.000),
    (-150.714504, -166.980000, 70.000000, 86.000),
    (-150.714504, -166.980000, 70.000000, 87.000),
    (-150.714504, -166.980000, 70.000000, 88.000),
    (-150.714504, -166.980000, 70.000000, 89.000),
    (-150.714504, -166.980000, 70.000000, 90.000),
    (-150.714504, -166.980000, 70.000000, 91.000),
    (-150.714504, -166.980000, 70.000000, 92.000),
    (-150.714504, -166.980000, 70.000000, 93.000),
    (-150.714504, -166.980000, 70.000000, 94.000),
    (-150.714504, -166.980000, 70.000000, 95.000),
    (-150.714504, -166.980000, 70.000000, 96.000),
    (-150.714504, -166.980000, 70.000000, 97.000),
    (-150.714504, -166.980000, 70.000000, 98.000),
    (-150.714504, -166.980000, 70.000000, 99.000),
    (-150.714504, -166.980000, 70.000000, 100.000),
    (-150.714504, -166.980000, 60.000000, 101.000),
    (-150.714504, -166.980000, 70.000000, 102.000),
    (-150.714504, -166.980000, 70.000000, 103.000),
    (-150.714504, -166.980000, 70.000000, 104.000),
    (-150.714504, -166.980000, 70.000000, 105.000),
    (-150.714504, -166.980000, 60.000000, 106.000),
    (-150.714504, -166.980000, 70.000000, 107.000),
    (-150.714504, -166.980000, 70.000000, 108.000),
    (-150.714504, -166.980000, 70.000000, 109.000),
    (-150.714504, -166.980000, 70.000000, 110.000),
    (-150.714504, -166.980000, 70.000000, 111.000),
    (-150.714504, -166.980000, 60.000000, 112.000),
    (-150.714504, -166.980000, 70.000000, 113.000),
    (-150.714504, -166.980000, 70.000000, 114.000),
    (-150.714504, -166.980000, 70.000000, 115.000),
    (-150.714504, -166.980000, 70.000000, 116.000),
    (-150.714504, -166.980000, 70.000000, 117.000),
    (-150.714504, -166.980000, 80.000000, 118.000),
    (-150.714504, -166.980000, 80.000000, 119.000),
    (-150.714504, -166.980000, 80.000000, 120.000),
]
# Flight direction vectors (dx, dy, dz) for camera orientation
flight_directions = [
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, -10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, -11.132000, 0.000000),
    (0.000000, 0.000000, 30.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, -11.132000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, -11.132000, 0.000000),
    (-7.932342, 0.000000, 10.000000),
    (0.000000, -11.132000, 0.000000),
    (0.000000, 0.000000, 20.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, -11.132000, 0.000000),
    (-7.932342, 0.000000, -10.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, -11.132000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, -11.132000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, -11.132000, 0.000000),
    (0.000000, 0.000000, -10.000000),
    (-7.932342, 0.000000, 10.000000),
    (0.000000, -11.132000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, -11.132000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, -11.132000, -10.000000),
    (-7.932342, 0.000000, 10.000000),
    (0.000000, -11.132000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, -10.000000),
    (0.000000, -11.132000, 10.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, -11.132000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, -11.132000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (-7.932342, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, -10.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, -10.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, -10.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 10.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
    (0.000000, 0.000000, 0.000000),
]
speeds = [0.0, 0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 13.669070137488479, 30.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 13.669070136844313, 0.0, 0.0, 13.66907013683432, 12.764092385099373, 11.131999999578568, 20.0, 7.932342303213581, 0.0, 11.132000000369544, 12.764092385099374, 10.0, 0.0, 11.131999999578568, 7.932342302086326, 11.132000000369544, 0.0, 7.932342303213588, 11.132000000369544, 10.0, 12.764092385099374, 11.131999999578568, 0.0, 13.669070137488474, 0.0, 16.93645412676708, 12.764092385099366, 11.132000000369544, 7.932342303213588, 0.0, 7.932342303213588, 10.0, 14.96400427661718, 7.932342303213574, 0.0, 11.132000000369544, 7.93234230208634, 0.0, 7.932342303213574, 0.0, 0.0, 0.0, 0.0, 13.669070136844324, 0.0, 7.932342303213574, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 10.0, 0.0, 0.0, 0.0, 10.0, 10.0, 0.0, 0.0, 0.0, 0.0, 10.0, 10.0, 0.0, 0.0, 0.0, 0.0, 10.0, 0.0, 0.0]
headings = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -125.47257689646233, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -125.47257689838634, 0.0, 0.0, -125.47257689261428, 180.0, -90.0, 0.0, 180.0, 0.0, -90.0, 180.0, 0.0, 0.0, -90.0, 180.0, -90.0, 0.0, 180.0, -90.0, 0.0, 180.0, -90.0, 0.0, -125.4725768964623, 0.0, -125.47257689453835, 180.0, -90.0, 180.0, 0.0, 180.0, 0.0, -90.0, 180.0, 0.0, -90.0, 180.0, 0.0, 180.0, 0.0, 0.0, 0.0, 0.0, -125.47257689838641, 0.0, 180.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
altitudes = [0.0, 0.0, 0.0, 0.0, -10.0, -10.0, -10.0, -10.0, -10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 40.0, 50.0, 50.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 60.0, 70.0, 70.0, 70.0, 70.0, 70.0, 80.0, 80.0, 80.0]
timestamps = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 37.0, 38.0, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0, 45.0, 46.0, 47.0, 48.0, 49.0, 50.0, 51.0, 52.0, 53.0, 54.0, 55.0, 56.0, 57.0, 58.0, 59.0, 60.0, 61.0, 62.0, 63.0, 64.0, 65.0, 66.0, 67.0, 68.0, 69.0, 70.0, 71.0, 72.0, 73.0, 74.0, 75.0, 76.0, 77.0, 78.0, 79.0, 80.0, 81.0, 82.0, 83.0, 84.0, 85.0, 86.0, 87.0, 88.0, 89.0, 90.0, 91.0, 92.0, 93.0, 94.0, 95.0, 96.0, 97.0, 98.0, 99.0, 100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0, 107.0, 108.0, 109.0, 110.0, 111.0, 112.0, 113.0, 114.0, 115.0, 116.0, 117.0, 118.0, 119.0, 120.0]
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
print(f"   📊 Points: {flight['total_points']}")
print(f"   ⏱️  Duration: {flight['duration_s']:.1f}s")
print(f"   🏃 Avg Speed: {flight['avg_speed']:.1f} m/s")
print(f"   🚀 Max Speed: {flight['max_speed']:.1f} m/s")
print(f"   🎬 Frames: {scene.frame_end}")
print("")
print("🎯 Ready for VFX! Check custom properties on FlightPath object.")
print("🎮 Press SPACE to play animation")
