"""Blender Add-on MVP for Enhanced GPS Flight Generation."""
bl_info = {
    "name": "GPS Flight Tracker (Enhanced)",
    "blender": (4, 0, 0),
    "category": "Import-Export",
    "version": (0, 1, 0),
    "author": "Your Name",
    "description": "Generate enriched flight path (markers, camera, unified script) from SRT/MP4.",
}

import bpy  # type: ignore
from bpy.props import StringProperty, BoolProperty, FloatProperty
from bpy.props import CollectionProperty
from bpy.types import Operator, Panel, PropertyGroup
from pathlib import Path

from ..generation import generate_flight  # relative import (package -> tracker_enhanced)
from ..phase1_enrich import compute_enriched_metrics
from ..core import SRTParser, CoordinateConverter, MP4MetadataExtractor


class GPSFLIGHT_Props(PropertyGroup):  # pragma: no cover
    srt_path = StringProperty(name="SRT File", subtype='FILE_PATH')  # type: ignore
    mp4_path = StringProperty(name="MP4 File", subtype='FILE_PATH')  # type: ignore
    scale = FloatProperty(name="Scale", default=1000.0, min=1.0, max=10000.0)  # type: ignore
    use_markers = BoolProperty(name="Markers", default=True)  # type: ignore
    use_camera = BoolProperty(name="Camera", default=True)  # type: ignore
    unified_only = BoolProperty(name="Unified Only", default=True)  # type: ignore
    export_csv = BoolProperty(name="CSV", default=False)  # type: ignore
    inline_objects = BoolProperty(name="Inline Objects", default=False, description="Directly create objects in scene instead of (or in addition to) scripts")  # type: ignore
    output_dir = StringProperty(name="Output Dir", subtype='DIR_PATH', description="Optional directory to write artifacts; blank = current")  # type: ignore
    preview_duration = StringProperty(name="Duration", default="-", description="Computed duration preview")  # type: ignore
    preview_alt = StringProperty(name="Alt Range", default="-", description="Min/Max altitude preview")  # type: ignore
    log_text = StringProperty(name="Log", default="")  # type: ignore
    status = StringProperty(name="Status", default="Idle")  # type: ignore


class GPSFLIGHT_OT_generate(Operator):
    bl_idname = "gpsflight.generate"
    bl_label = "Generate Flight"
    bl_description = "Generate enriched flight scripts from SRT (and optional MP4)"

    def execute(self, context):  # pragma: no cover
        props = context.scene.gpsflight_props
        if not props.srt_path:
            self.report({'ERROR'}, "SRT path required")
            return {'CANCELLED'}
        try:
            # Custom output dir handling
            base_output = None
            if props.output_dir:
                out_dir = Path(bpy.path.abspath(props.output_dir))
                out_dir.mkdir(parents=True, exist_ok=True)
                base_output = str(out_dir / (Path(props.srt_path).stem + "_enhanced.py"))
            result = generate_flight(
                srt=props.srt_path,
                mp4=props.mp4_path or None,
                scale=props.scale,
                markers=props.use_markers,
                camera=props.use_camera,
                csv=props.export_csv,
                unified_only=props.unified_only,
                base_output=base_output,
            )
            # Inline object creation (simplified reuse of enriched base script behavior)
            if props.inline_objects:
                # Parse again for inline creation
                parser = SRTParser(props.srt_path)
                gps_points = parser.parse()
                conv = CoordinateConverter(gps_points, props.scale)
                coords = conv.to_blender_coordinates()
                # Simple recreate of enriched geometry portion
                bpy.ops.object.select_all(action='SELECT')
                    # ---- Drag & Drop Multi-Import Operator ----

                bpy.ops.object.delete(use_global=False)
                bpy.ops.object.empty_add(type='SINGLE_ARROW', location=(0,0,0))
                flight = bpy.context.active_object
                flight.name = 'FlightPath'
                flight.empty_display_size = 2.0
                frame_rate = result['frame_rate']
                bpy.context.scene.render.fps = int(frame_rate)
                if coords:
                    bpy.context.scene.frame_end = int(coords[-1][3]*frame_rate)+10
                import bmesh, math
                from mathutils import Vector, Quaternion
                def calc_rot(a,b):
                    direction = Vector(b) - Vector(a)
                    if direction.length < 1e-6:
                        return Quaternion((1,0,0,0))
                    direction.normalize()
                    up = Vector((0,1,0))
                    d = direction.dot(up)
                    if d > 0.999: return Quaternion((1,0,0,0))
                    if d < -0.999: return Quaternion((0,0,0,1))
                    axis = up.cross(direction).normalized()
                    import math as _m
                    angle = _m.acos(max(-1.0, min(1.0, d)))
                    return Quaternion(axis, angle)
                for i,(x,y,z,t) in enumerate(coords):
                    f = int(t*frame_rate)+1
                    flight.location = (x,y,z); flight.keyframe_insert('location', frame=f)
                    if i < len(coords)-1:
                        rot = calc_rot((x,y,z), coords[i+1][:3])
                    elif i>0:
                        rot = calc_rot(coords[i-1][:3], (x,y,z))
                    else:
                        rot = Quaternion((1,0,0,0))
                    flight.rotation_quaternion = rot; flight.keyframe_insert('rotation_quaternion', frame=f)
                mesh = bpy.data.meshes.new('FlightPathMesh')
                obj = bpy.data.objects.new('FlightPathVisualization', mesh)
                bpy.context.collection.objects.link(obj)
                bm = bmesh.new()
                vs=[]
                for x,y,z,_ in coords:
                    vs.append(bm.verts.new((x,y,z)))
                for i in range(len(vs)-1):
                    bm.edges.new((vs[i], vs[i+1]))
                bm.to_mesh(mesh); bm.free()
            # Update preview metrics (already computed in metadata via generate_flight path) - recompute quickly
            if props.srt_path:
                parser = SRTParser(props.srt_path)
                pts = parser.parse()
                if pts:
                    conv = CoordinateConverter(pts, props.scale)
                    coords = conv.to_blender_coordinates()
                    if coords:
                        duration = coords[-1][3] - coords[0][3]
                        alts = [c[2] for c in coords]
                        props.preview_duration = f"{duration:.1f}s"
                        props.preview_alt = f"{min(alts):.1f}/{max(alts):.1f}"
            props.log_text = (props.log_text + f"Generated: {result['base_script']}\n")[ -4000: ]
        except Exception as e:
            props.status = f"Error: {e}"
            self.report({'ERROR'}, props.status)
            return {'CANCELLED'}
        props.status = f"OK: {result['points']} pts -> {result['base_script']}"
        self.report({'INFO'}, props.status)
        return {'FINISHED'}


class GPSFLIGHT_PT_panel(Panel):
    bl_idname = "GPSFLIGHT_PT_panel"
    bl_label = "GPS Flight Enhanced"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'GPS Flight'

    def draw(self, context):  # pragma: no cover
        props = context.scene.gpsflight_props
        layout = self.layout
        col = layout.column(align=True)
        col.prop(props, "srt_path")
        col.prop(props, "mp4_path")
        col.prop(props, "scale")
        row = col.row(align=True)
        row.prop(props, "use_markers")
        row.prop(props, "use_camera")
        col.prop(props, "output_dir")
        row = col.row(align=True)
        row.prop(props, "unified_only")
        row.prop(props, "export_csv")
        row = col.row(align=True)
        row.prop(props, "inline_objects")
        col.separator()
        metrics = col.box()
        metrics.label(text="Preview Metrics")
        rowm = metrics.row(); rowm.label(text=f"Duration: {props.preview_duration}")
        rowm = metrics.row(); rowm.label(text=f"Alt(min/max): {props.preview_alt}")
        col.operator("gpsflight.generate", icon='PLAY')
        if props.status:
            col.label(text=props.status[:64])
        log_box = col.box(); log_box.label(text="Log")
        for line in props.log_text.splitlines()[-5:]:
            log_box.label(text=line[:60])
    col.separator()
    col.label(text="Batch Import")
    col.operator("gpsflight.import_batch", icon='FILE_FOLDER')


classes = (
    GPSFLIGHT_Props,
    GPSFLIGHT_OT_generate,
    GPSFLIGHT_PT_panel,
)


def register():  # pragma: no cover
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.gpsflight_props = bpy.props.PointerProperty(type=GPSFLIGHT_Props)


def unregister():  # pragma: no cover
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    if hasattr(bpy.types.Scene, 'gpsflight_props'):
        del bpy.types.Scene.gpsflight_props


if __name__ == "__main__":  # pragma: no cover
    register()
