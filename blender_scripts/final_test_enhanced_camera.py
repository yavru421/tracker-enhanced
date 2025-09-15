# Phase 4 camera follow augmentation
import bpy
flight = bpy.data.objects.get('FlightPath')
if flight is None:
    print('FlightPath object not found; run base script first.')
else:
    # Add camera if missing
    cam = None
    for o in bpy.data.objects:
        if o.type == 'CAMERA':
            cam = o; break
    if cam is None:
        bpy.ops.object.camera_add(location=(0,-20.0,10.0))
        cam = bpy.context.active_object
    cam.parent = flight
    cam.location = (0,-20.0,10.0)
    c = cam.constraints.new('TRACK_TO')
    c.target = flight
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    print('Camera follow setup complete (Phase 4).')
