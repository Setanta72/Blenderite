# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender

"""
Panels module - UI panels for the Blenderite addon.
"""

import bpy


class BLENDERITE_PT_main_panel(bpy.types.Panel):
    """Blenderite main control panel"""
    bl_label = "Blenderite"
    bl_idname = "BLENDERITE_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Blenderite'

    def draw(self, context):
        layout = self.layout

        # === SETUP SECTION ===
        box = layout.box()
        box.label(text="Setup", icon='TOOL_SETTINGS')

        # Template selector row
        row = box.row(align=True)
        row.label(text="Size:")
        op = row.operator("blenderite.create_all", text="S")
        op.template = 'SMALL'
        op = row.operator("blenderite.create_all", text="M")
        op.template = 'MEDIUM'
        op = row.operator("blenderite.create_all", text="L")
        op.template = 'LARGE'

        # Or separate buttons
        col = box.column(align=True)
        col.operator("blenderite.create_studio", text="Studio Only", icon='LIGHT')
        col.operator("blenderite.create_materials", text="Materials Only", icon='MATERIAL')

        layout.separator()

        # === LIGHTING SECTION ===
        box = layout.box()
        box.label(text="Lighting", icon='LIGHT_SUN')

        col = box.column(align=True)
        op = col.operator("blenderite.set_lighting", text="Left", icon='TRIA_LEFT')
        op.mode = 'LEFT'
        op = col.operator("blenderite.set_lighting", text="Right", icon='TRIA_RIGHT')
        op.mode = 'RIGHT'
        op = col.operator("blenderite.set_lighting", text="Both", icon='ARROW_LEFTRIGHT')
        op.mode = 'BOTH'

        layout.separator()

        # === BACKGROUND SECTION ===
        box = layout.box()
        box.label(text="Background", icon='IMAGE_BACKGROUND')

        row = box.row(align=True)
        op = row.operator("blenderite.set_background", text="White")
        op.mode = 'WHITE'
        op = row.operator("blenderite.set_background", text="Transparent")
        op.mode = 'TRANSPARENT'

        layout.separator()

        # === HDRI ENVIRONMENT SECTION ===
        box = layout.box()
        box.label(text="HDRI Environment", icon='WORLD')

        box.operator("blenderite.load_hdri", text="Load HDRI...", icon='FILE_IMAGE')

        # Show controls only when an HDRI is loaded
        world = context.scene.world
        has_hdri = False
        if world and world.use_nodes:
            has_hdri = world.node_tree.nodes.get('BLENDERITE_HDRI_Mapping') is not None

        if has_hdri:
            # Rotation controls
            col = box.column(align=True)
            row = col.row(align=True)
            op = row.operator("blenderite.rotate_hdri", text="", icon='TRIA_LEFT')
            op.angle = -15.0
            row.label(text=f"{context.scene.blenderite_hdri_rotation:.0f}°")
            op = row.operator("blenderite.rotate_hdri", text="", icon='TRIA_RIGHT')
            op.angle = 15.0

            # Fine rotation
            row = col.row(align=True)
            op = row.operator("blenderite.rotate_hdri", text="-5°")
            op.angle = -5.0
            row.operator("blenderite.reset_hdri_rotation", text="Reset")
            op = row.operator("blenderite.rotate_hdri", text="+5°")
            op.angle = 5.0

            # Strength slider
            box.prop(context.scene, "blenderite_hdri_strength", text="Strength", slider=True)

            # Background visibility toggle
            bg_visible = context.scene.blenderite_hdri_bg_visible
            if bg_visible:
                icon = 'HIDE_OFF'
                label = "Background: Visible"
            else:
                icon = 'HIDE_ON'
                label = "Background: Hidden"
            box.operator("blenderite.toggle_hdri_background", text=label, icon=icon)

            # Remove button
            box.operator("blenderite.remove_hdri", text="Remove HDRI", icon='X')
        else:
            col = box.column(align=True)
            col.scale_y = 0.8
            col.label(text="Load a .hdr or .exr file")
            col.label(text="for environment lighting")

        layout.separator()

        # === RENDER SECTION ===
        box = layout.box()
        box.label(text="Render", icon='RENDER_STILL')
        box.operator("blenderite.quick_render", text="Render (F12)", icon='RENDER_STILL')

        layout.separator()

        # === HELP SECTION ===
        box = layout.box()
        box.label(text="Help", icon='QUESTION')
        box.operator("blenderite.show_instructions", text="Quick Start Guide", icon='HELP')

        # Quick tips
        col = box.column(align=True)
        col.scale_y = 0.8
        col.label(text="Workflow:", icon='THREE_DOTS')
        col.label(text="  1. Create setup (S/M/L)")
        col.label(text="  2. Import CAD model")
        col.label(text="  3. Open Asset Browser below")
        col.label(text="  4. Drag materials onto model")
        col.label(text="  5. Adjust lighting")
        col.label(text="  6. Numpad 0 = camera view")
        col.label(text="  7. Render (F12)!")

        layout.separator()

        # Tips box
        box = layout.box()
        box.label(text="Tips:", icon='INFO')
        col = box.column(align=True)
        col.scale_y = 0.7
        col.label(text="Asset Browser: Editor Type menu")
        col.label(text="  (bottom-left corner icon)")
        col.label(text="Camera view: Numpad 0")
        col.label(text="Material preview: Z key")

        layout.separator()

        # === ASSET LIBRARY SECTION ===
        box = layout.box()
        box.label(text="Asset Library", icon='ASSET_MANAGER')

        # Library registration
        col = box.column(align=True)
        col.operator("blenderite.register_asset_library",
                     text="Register Blenderite Library", icon='CHECKMARK')
        col.operator("blenderite.register_custom_library",
                     text="Add Custom Library...", icon='FILE_FOLDER')

        box.separator()

        # Import tools
        box.label(text="Expand Library:", icon='IMPORT')
        col = box.column(align=True)
        col.operator("blenderite.import_pbr_textures",
                     text="Import PBR Textures...", icon='IMAGE_DATA')
        col.operator("blenderite.import_prop",
                     text="Import 3D Props...", icon='MESH_DATA')

        box.separator()

        # Build tool
        box.operator("blenderite.build_asset_library",
                     text="Build Asset Library", icon='FILE_BLEND')

        # Info
        col = box.column(align=True)
        col.scale_y = 0.7
        col.label(text="PBR: auto-detects map types")
        col.label(text="  from filename suffixes")
        col.label(text="Free textures: polyhaven.com")
        col.label(text="  or ambientcg.com")


# List of all panel classes
PANEL_CLASSES = [
    BLENDERITE_PT_main_panel,
]


def register():
    for cls in PANEL_CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(PANEL_CLASSES):
        bpy.utils.unregister_class(cls)
