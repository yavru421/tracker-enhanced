# GPS to Blender Animation Tool

This tool extracts GPS data from DJI drone SRT subtitle files and MP4 metadata, then converts them into Blender keyframe animations for creating flight path visualizations.

## Features

- ✈️ Parses GPS coordinates from DJI SRT files
- 📹 Extracts metadata from MP4 files using exiftool
- 🎯 Converts GPS coordinates to Blender coordinate system
- 🎬 Generates Blender Python scripts with keyframe animations
- 🏹 Creates arrow empty object that points in flight direction
- 🔄 Smooth rotation transitions between waypoints
- 📊 Creates visual flight path mesh
- 🎨 Applies materials for better visualization

## Files in this Project

- `gps_to_blender.py` - Main Python application
- `run_converter.bat` - Windows batch script for easy execution
- `requirements.txt` - Dependencies information
- `DJI_0010.SRT` - GPS data from drone (your input file)
- `DJI_0010.MP4` - Video file from drone (your input file)
- `README.md` - This file

## Quick Start (Windows)

1. **Double-click `run_converter.bat`** - This will automatically:
   - Check for Python installation
   - Run the converter with your SRT and MP4 files
   - Generate `flight_animation.py`

2. **Open Blender** and go to the Scripting workspace

3. **Open the generated script**: `flight_animation.py`

4. **Run the script** - It will create:
   - `FlightPath` arrow empty object with directional keyframe animation
   - Arrow automatically rotates to face flight direction
   - `FlightPathVisualization` mesh showing the complete path
   - Red material for path visibility

## Manual Usage

```bash
python gps_to_blender.py --srt DJI_0010.SRT --mp4 DJI_0010.MP4 --output flight_animation.py
```

### Command Line Options

- `--srt` (required) - Path to SRT file containing GPS data
- `--mp4` (required) - Path to MP4 file for metadata
- `--output` - Output Blender script filename (default: `flight_animation.py`)
- `--scale` - Scaling factor for coordinates (default: 1000.0)
- `--fps` - Animation frame rate (default: 24.0, auto-detected from MP4)

### Examples

```bash
# Basic usage
python gps_to_blender.py --srt DJI_0010.SRT --mp4 DJI_0010.MP4

# Custom output file and scaling
python gps_to_blender.py --srt DJI_0010.SRT --mp4 DJI_0010.MP4 --output my_flight.py --scale 500

# Different frame rate
python gps_to_blender.py --srt DJI_0010.SRT --mp4 DJI_0010.MP4 --fps 30
```

## Requirements

### Python
- Python 3.6 or higher
- Standard library modules (no pip installs required)

### Optional: ExifTool
For MP4 metadata extraction, install ExifTool:
- **Windows**: `choco install exiftool` or download from https://exiftool.org/
- **macOS**: `brew install exiftool`
- **Linux**: `apt-get install libimage-exiftool-perl`

*Note: The tool works without ExifTool but will use default values for video metadata.*

## How It Works

1. **SRT Parsing**: Extracts GPS coordinates from subtitle entries like:
   ```
   GPS(-89.7248,44.3567,14) BAROMETER:46.7
   ```

2. **Coordinate Conversion**:
   - Uses first GPS point as origin (0,0,0)
   - Converts longitude/latitude to approximate meters
   - Maps to Blender coordinate system:
     - Longitude (East/West) → X axis
     - Latitude (North/South) → Y axis
     - Altitude (Up/Down) → Z axis

3. **Blender Script Generation**: Creates Python script that:
   - Clears existing objects
   - Creates empty object for animation
   - Sets keyframes based on GPS timestamps
   - Creates visual path mesh
   - Applies red emission material

## Troubleshooting

### "No GPS points found"
- Check that your SRT file contains GPS data in the expected format
- Verify the file is not corrupted or empty

### "ExifTool not found"
- This is just a warning - the tool will continue with default video settings
- Install ExifTool if you need precise video metadata

### Animation appears too small/large in Blender
- Adjust the `--scale` parameter (try values between 100-5000)
- The default scale of 1000 works well for most drone flights

### Path appears flat (no altitude variation)
- Check if your SRT file contains altitude data
- Altitude scaling is different from horizontal scaling (divided by 10)

## Enhanced Pipeline (New)

For enriched outputs (markers, camera follow, CSV, unified script):

```bash
python generate_enhanced_flight.py --srt data/DJI_0010.SRT --mp4 data/DJI_0010.MP4 --auto-base --markers --camera --csv
# Single unified script only:
python generate_enhanced_flight.py --srt data/DJI_0010.SRT --mp4 data/DJI_0010.MP4 --auto-base --unified-only --csv
```

Or via packaged CLI once installed:

```bash
flightgen --srt data/DJI_0010.SRT --mp4 data/DJI_0010.MP4 --markers --camera --csv --unified
```

## Distribution / Installation

Build wheel & install locally:

```bash
python -m build
pip install dist/tracker_enhanced-0.1.0-py3-none-any.whl
```

Expose CLI after install: `flightgen`

## Versioning
Version stored in `VERSION` and exposed as `tracker_enhanced.__version__`.

## Sample Output

Your generated Blender script will create:

```
Flight path animation setup complete!
Empty object 'FlightPath' created with 110 keyframes
Red path visualization added to scene

Stats:
- Start position: (0.00, 0.00, 0.00)
- End position: (-3.21, 7.42, 0.50)
- Duration: 110.0 seconds
```

## Customization

You can modify the generated Blender script to:
- Change the material color and properties
- Add camera following the empty object
- Create particle systems along the path
- Add terrain or environment objects
- Export animation to video

## License

This tool is provided as-is for educational and creative purposes. Feel free to modify and distribute.
