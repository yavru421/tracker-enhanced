"""Simple GPS Flight Blender Add-on

Minimal self-contained add-on: select SRT (+ optional MP4), scale, Generate.
Creates animated FlightPath empty + path mesh directly in scene.
No external script artifacts; pure inline generation.

Install: Zip the folder 'blender_simple_addon' (so zip root contains this __init__.py)
Blender > Preferences > Add-ons > Install... > choose zip.
Panel: 3D View > N panel > 'GPS Simple'.
"""
bl_info = {
    "name": "GPS Flight Simple",
    "author": "Your Name",
    "version": (0, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > GPS Simple",
    "description": "Import DJI SRT flight path as animated object (simple)",
    "category": "Import-Export",
}

import bpy  # type: ignore
from bpy.props import StringProperty, FloatProperty
from bpy.types import Operator, Panel, PropertyGroup
from pathlib import Path
import re, math, subprocess, json


def _parse_srt(srt_file: str):
    text = Path(srt_file).read_text(encoding='utf-8', errors='ignore')
    blocks = text.strip().split('\n\n')
    pts = []
    for block in blocks:
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue
        timing = lines[1]
        start = timing.split(' --> ')[0]
        try:
            hh, mm, rest = start.split(':')
            ss, ms = rest.split(',')
            ts = int(hh)*3600+int(mm)*60+int(ss)+int(ms)/1000.0
        except Exception:
            continue
        for line in lines[2:]:
            m = re.search(r"GPS\(([^,]+),([^,]+),([^)]+)\)", line)
            if m:
                try:
                    lon = float(m.group(1)); lat = float(m.group(2)); alt = float(m.group(3))
                    pts.append((lon, lat, alt, ts))
                except ValueError:
                    pass
                break
    return pts

def _frame_rate(mp4: str | None):
    if not mp4 or not Path(mp4).exists():
        return 24.0
    try:
        r = subprocess.run(["exiftool", "-json", mp4], capture_output=True, text=True, timeout=5)
        data = json.loads(r.stdout)[0]
        v = data.get("VideoFrameRate")
        return float(v) if v else 24.0
    except Exception:
        return 24.0

def _to_blender(points, scale):
    if not points:
        return []
    origin = points[0]
    base_lat_cos = math.cos(math.radians(origin[1]))
    out = []
    for lon, lat, alt, ts in points:
        dlon = lon - origin[0]
        dlat = lat - origin[1]
        x = dlon * 111_320 * base_lat_cos
        y = dlat * 111_320
        z = alt - origin[2]
        x *= scale/1000.0; y *= scale/1000.0; z *= scale/100.0
        out.append((x,y,z,ts))
    return out

class GPS_SIMPLE_Props(PropertyGroup):  # pragma: no cover
    srt_path: StringProperty(name="SRT", subtype='FILE_PATH')  # type: ignore
    mp4_path: StringProperty(name="MP4", subtype='FILE_PATH')  # type: ignore
    scale: FloatProperty(name="Scale", default=1000.0, min=10.0, max=20000.0)  # type: ignore
    status: StringProperty(name="Status", default="Idle")  # type: ignore


class GPS_SIMPLE_OT_generate(Operator):
    bl_idname = "gpssimple.generate"
    bl_label = "Generate Flight"
    bl_description = "Generate animated flight path from SRT"

    def execute(self, context):  # pragma: no cover
        p = context.scene.gps_simple_props
        if not p.srt_path:
            self.report({'ERROR'}, "Select SRT file")
            return {'CANCELLED'}
        try:
            pts = _parse_srt(bpy.path.abspath(p.srt_path))
            if not pts:
                raise ValueError("No points parsed")
            fr = _frame_rate(bpy.path.abspath(p.mp4_path) if p.mp4_path else None)
            coords = _to_blender(pts, p.scale)
            bpy.ops.object.select_all(action='SELECT')
            bpy.ops.object.delete(use_global=False)
            bpy.ops.object.empty_add(type='SINGLE_ARROW', location=(0,0,0))
            flight = context.active_object; flight.name='FlightPath'; flight.empty_display_size=2.0
            scene = context.scene; scene.render.fps = int(fr)
            if coords:
                scene.frame_end = int(coords[-1][3]*fr)+10
            import bmesh
            from mathutils import Vector, Quaternion
            def dir_rot(a,b):
                d = Vector(b)-Vector(a)
                if d.length < 1e-6: return Quaternion((1,0,0,0))
                d.normalize(); up = Vector((0,1,0)); dot = d.dot(up)
                if dot > 0.999: return Quaternion((1,0,0,0))
                if dot < -0.999: return Quaternion((0,0,0,1))
                axis = up.cross(d).normalized(); import math
                ang = math.acos(max(-1.0,min(1.0,dot)))
                return Quaternion(axis, ang)
            for i,(x,y,z,t) in enumerate(coords):
                f = int(t*fr)+1
                flight.location=(x,y,z); flight.keyframe_insert('location', frame=f)
                if i < len(coords)-1:
                    rot = dir_rot((x,y,z), coords[i+1][:3])
                elif i>0:
                    rot = dir_rot(coords[i-1][:3], (x,y,z))
                else:
                    rot = Quaternion((1,0,0,0))
                flight.rotation_quaternion = rot; flight.keyframe_insert('rotation_quaternion', frame=f)
            mesh = bpy.data.meshes.new('FlightPathMesh')
            obj = bpy.data.objects.new('FlightPathVisualization', mesh)
            context.collection.objects.link(obj)
            bm = bmesh.new(); vs=[]
            for x,y,z,_ in coords: vs.append(bm.verts.new((x,y,z)))
            for i in range(len(vs)-1): bm.edges.new((vs[i], vs[i+1]))
            bm.to_mesh(mesh); bm.free()
            p.status = f"OK: {len(coords)} pts, fr={fr:.2f}"; self.report({'INFO'}, p.status)
        except Exception as e:
            p.status = f"Error: {e}"; self.report({'ERROR'}, p.status)
            return {'CANCELLED'}
        return {'FINISHED'}


class GPS_SIMPLE_PT_panel(Panel):  # pragma: no cover
    bl_idname = "GPS_SIMPLE_PT_panel"
    bl_label = "GPS Simple"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'GPS Simple'
    def draw(self, context):
        p = context.scene.gps_simple_props
        col = self.layout.column(align=True)
        col.prop(p, 'srt_path')
        col.prop(p, 'mp4_path')
        col.prop(p, 'scale')
        col.operator('gpssimple.generate', icon='PLAY')
        if p.status: col.label(text=p.status[:60])


classes = (GPS_SIMPLE_Props, GPS_SIMPLE_OT_generate, GPS_SIMPLE_PT_panel)

def register():  # pragma: no cover
    for c in classes: bpy.utils.register_class(c)
    bpy.types.Scene.gps_simple_props = bpy.props.PointerProperty(type=GPS_SIMPLE_Props)

def unregister():  # pragma: no cover
    for c in reversed(classes): bpy.utils.unregister_class(c)
    if hasattr(bpy.types.Scene, 'gps_simple_props'): del bpy.types.Scene.gps_simple_props

if __name__ == '__main__':  # pragma: no cover
    register()
