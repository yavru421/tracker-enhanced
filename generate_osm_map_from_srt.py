import re
from staticmap import StaticMap, CircleMarker
from PIL import Image
import sys

# Usage: python generate_osm_map_from_srt.py DJI_0010.SRT output_map.png

def parse_gps_from_srt(srt_path):
    gps_coords = []
    gps_pattern = re.compile(r"GPS\((-?\d+\.\d+),(-?\d+\.\d+),\d+\)")
    with open(srt_path, 'r') as f:
        for line in f:
            match = gps_pattern.search(line)
            if match:
                lon, lat = float(match.group(1)), float(match.group(2))
                gps_coords.append((lon, lat))
    return gps_coords

def get_bbox(coords):
    lons, lats = zip(*coords)
    return min(lons), min(lats), max(lons), max(lats)

def main():
    if len(sys.argv) < 3:
        print("Usage: python generate_osm_map_from_srt.py <input.SRT> <output.png>")
        sys.exit(1)
    srt_path = sys.argv[1]
    out_path = sys.argv[2]
    coords = parse_gps_from_srt(srt_path)
    if not coords:
        print("No GPS data found in SRT file.")
        sys.exit(1)
    min_lon, min_lat, max_lon, max_lat = get_bbox(coords)
    # Center and zoom calculation (simple, can be improved)
    center_lon = (min_lon + max_lon) / 2
    center_lat = (min_lat + max_lat) / 2
    m = StaticMap(1024, 1024, url_template='https://a.tile.openstreetmap.org/{z}/{x}/{y}.png')
    # Add a marker for each GPS point
    for lon, lat in coords:
        m.add_marker(CircleMarker((lon, lat), 'red', 6))
    image = m.render(zoom=17, center=(center_lon, center_lat))
    image.save(out_path)
    print(f"Map image saved to {out_path}")
    # Optionally, save bbox metadata
    with open(out_path + '.bbox.txt', 'w') as f:
        f.write(f"min_lon: {min_lon}\nmin_lat: {min_lat}\nmax_lon: {max_lon}\nmax_lat: {max_lat}\n")
    print(f"Bounding box saved to {out_path}.bbox.txt")

if __name__ == "__main__":
    main()
