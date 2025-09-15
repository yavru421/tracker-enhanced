# Blender Setup and Usage Guide

## Installing Blender

1. **Download Blender** (free) from: https://www.blender.org/download/
2. **Install** following the standard process for your operating system
3. **Launch Blender** - you'll see the default scene with a cube

## Running Your Flight Animation Script

### Method 1: Scripting Workspace (Recommended)

1. **Open Blender**
2. **Switch to Scripting workspace** - click "Scripting" at the top of the interface
3. **Open your script**:
   - Click "Open" in the text editor (or press Alt+O)
   - Navigate to your `flight_animation.py` file
   - Click "Open Text Block"
4. **Run the script** - click the "Play" button (▶) in the text editor header

### Method 2: Text Editor

1. **Open Blender**
2. **Add a Text Editor**:
   - In any workspace, change one panel to Text Editor
   - Click the editor type icon and select "Text Editor"
3. **Open and run your script** (same as Method 1)

### Method 3: Command Line

```bash
blender --python flight_animation.py
```

## What the Script Does

When you run `flight_animation.py`, it will:

1. **Clear the scene** - removes default cube and other objects
2. **Create "FlightPath" arrow empty object** - this is your animated object that points in flight direction
3. **Set up keyframes** - 110 frames following your drone's GPS path with directional rotation
4. **Create visualization mesh** - red line showing the complete flight path
5. **Set frame range** - animation duration based on your video length

## Key Features

- **Directional Arrow**: The arrow automatically rotates to face the direction of flight
- **Smooth Transitions**: Quaternion interpolation provides smooth rotation between waypoints
- **Larger Display Size**: Arrow is sized for better visibility in 3D viewport
- **Accurate Timing**: Frame timing matches your original video frame rate

## Viewing the Animation

### Play Animation
- **Spacebar** - play/pause animation
- **Left/Right arrows** - step through frames
- **Home** - go to frame 1
- **End** - go to last frame

### Navigate the 3D View
- **Middle mouse button** - rotate view
- **Shift + Middle mouse** - pan view
- **Scroll wheel** - zoom in/out
- **Numpad 7** - top view
- **Numpad 1** - front view
- **Numpad 3** - side view

### Select Objects
- **Click** on objects to select them
- **FlightPath** - the animated arrow empty object that faces flight direction
- **FlightPathVisualization** - the red line showing full path

## Customizing Your Animation

### Camera Following (Optional)
To make the camera follow your drone:

1. **Select the camera** (camera icon in outliner)
2. **Add constraint**:
   - Properties panel > Object Constraints > Add Constraint > Track To
   - Target: FlightPath
   - Track Axis: -Z
   - Up Axis: Y

### Rendering Options
- **Viewport Shading**: Change top-right viewport shading to see materials
- **Render**: Press F12 to render current frame
- **Animation**: Render > Render Animation for full video

### Adjusting Scale
If your path appears too small or large:
1. **Select all objects** (A key)
2. **Scale** (S key, then type number, then Enter)
3. Or regenerate with different `--scale` parameter

## Troubleshooting

### "Script Error" or crashes
- Make sure you're using Blender 2.8 or newer
- The script clears the scene - save any important work first

### Animation appears static
- Check that the "FlightPath" object is selected
- Verify frame range in timeline (bottom of screen)
- GPS data might be very precise - try scaling up the scene

### Red path not visible
- Change viewport shading to "Material Preview" or "Rendered"
- The path uses an emission material for visibility

### Performance issues
- Large GPS datasets (1000+ points) may be slow
- Consider reducing data points or computer upgrade

## Next Steps

Once your basic animation works, you can:
- Add terrain or satellite imagery as background
- Create particle effects following the path
- Add a 3D drone model that follows the path
- Use the animation for video editing or presentations
- Export the path data for other applications

## Getting Help

- **Blender Documentation**: https://docs.blender.org/
- **Blender Community**: https://blender.community/
- **Video Tutorials**: Search "Blender keyframe animation" on YouTube
