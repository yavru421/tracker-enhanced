# 🚁 Drone's Eye View Camera System

## What's New: Camera Follows Flight Direction

The enhanced GPS tracking system now calculates the **actual flight direction** from your SRT data and orients the camera to look in the direction the drone was flying. This gives you a realistic "drone's eye view" for VFX work.

## How It Works

### 1. **Flight Direction Calculation**
- For each GPS point, calculates the direction vector to the next point
- Direction = (next_x - current_x, next_y - current_y, next_z - current_z)
- Handles the last point by using the previous direction

### 2. **Camera Orientation**
- Camera position follows the exact GPS coordinates (drone's location)
- Camera rotation is calculated to look in the flight direction
- Uses proper quaternion math to orient the camera correctly
- Accounts for Blender's camera coordinate system (looks down -Z axis)

### 3. **Animation**
- Both position AND rotation are keyframed for every GPS point
- Camera smoothly transitions between orientations as the drone changes direction
- Perfect sync with the drone's actual movement

## Files Generated

### **With Drone's Eye View:**
- `DJI_0010_drone_eye_view.py` - Complete with directional camera (120 points, 119s)
- `DJI_knoll_drone_eye_view.py` - Complete with directional camera (119 points, 118s)

### **Previous (Simple Follow):**
- `DJI_0010_flight.py` - Camera just follows position
- `DJI_knoll_flight.py` - Camera just follows position

## Usage in Blender

1. Open Blender
2. Go to Scripting workspace
3. Open one of the `*_drone_eye_view.py` files
4. Click "Run Script"
5. **Switch to Camera View** (Numpad 0) to see the drone's perspective
6. Press SPACE to play animation

## VFX Benefits

### **Realistic Perspective**
- Camera looks where the drone was actually looking
- Perfect for compositing CG elements into the flight path
- Matches the drone's actual field of view direction

### **Directional Data**
- Flight direction vectors available as `flight_directions[]` array
- Can drive particle systems, effects, or other elements
- Speed + direction = velocity vectors for physics simulations

### **Frame-Perfect Sync**
- Every frame has exact position and orientation data
- Perfect for aligning with real footage or adding CG elements
- Custom properties contain all metadata for further use

## Technical Details

The system calculates camera rotation using:
1. **Flight direction vector** from GPS data
2. **Orthogonal basis creation** for proper camera orientation
3. **Quaternion conversion** for smooth animation
4. **Blender coordinate system correction** (camera looks down -Z)

This gives you a true "drone's eye view" that matches how the drone was actually flying through 3D space!
