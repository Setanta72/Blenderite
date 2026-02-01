# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender

"""
Operators module - Blender operators for the Blenderite addon.
"""

import bpy
from ..core.config import TEMPLATES, INSTRUCTIONS_TEXT, log
from ..core.studio import (
    cleanup_scene, setup_render, create_studio, setup_workspace,
    set_lighting_mode, set_background_mode
)
from ..core.materials import create_materials


class BLENDERITE_OT_create_studio(bpy.types.Operator):
    """Create the Blenderite studio environment (lights, camera, ground)"""
    bl_idname = "blenderite.create_studio"
    bl_label = "Create Studio"
    bl_options = {'REGISTER', 'UNDO'}

    template: bpy.props.EnumProperty(
        name="Template",
        description="Studio size template",
        items=[
            ('SMALL', "Small", "Earbuds, rings, jewellery"),
            ('MEDIUM', "Medium", "Kettles, drills, mice"),
            ('LARGE', "Large", "Furniture, bicycles"),
        ],
        default='MEDIUM'
    )

    def execute(self, context):
        try:
            log(f"Creating {self.template} studio...")
            cleanup_scene()
            setup_render(self.template)
            create_studio(self.template)
            setup_workspace()
            self.report({'INFO'}, f"Studio created ({self.template})")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Studio creation failed: {e}")
            return {'CANCELLED'}


class BLENDERITE_OT_create_materials(bpy.types.Operator):
    """Create the Blenderite material library"""
    bl_idname = "blenderite.create_materials"
    bl_label = "Create Materials"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        try:
            create_materials()
            self.report({'INFO'}, "Materials library created")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Materials creation failed: {e}")
            return {'CANCELLED'}


class BLENDERITE_OT_create_all(bpy.types.Operator):
    """Create complete Blenderite setup (studio + materials)"""
    bl_idname = "blenderite.create_all"
    bl_label = "Create Full Setup"
    bl_options = {'REGISTER', 'UNDO'}

    template: bpy.props.EnumProperty(
        name="Template",
        description="Studio size template",
        items=[
            ('SMALL', "Small", "Earbuds, rings, jewellery"),
            ('MEDIUM', "Medium", "Kettles, drills, mice"),
            ('LARGE', "Large", "Furniture, bicycles"),
        ],
        default='MEDIUM'
    )

    def execute(self, context):
        try:
            log(f"Creating complete {self.template} setup...")
            cleanup_scene()
            setup_render(self.template)
            create_studio(self.template)
            create_materials()
            setup_workspace()
            self.report({'INFO'}, f"Complete setup created ({self.template})")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Setup failed: {e}")
            return {'CANCELLED'}


class BLENDERITE_OT_set_lighting(bpy.types.Operator):
    """Set lighting configuration"""
    bl_idname = "blenderite.set_lighting"
    bl_label = "Set Lighting"
    bl_options = {'REGISTER', 'UNDO'}

    mode: bpy.props.EnumProperty(
        name="Lighting Mode",
        items=[
            ('LEFT', "Left Only", "Left-hand lighting"),
            ('RIGHT', "Right Only", "Right-hand lighting"),
            ('BOTH', "Both Sides", "Two-sided lighting"),
        ],
        default='LEFT'
    )

    def execute(self, context):
        try:
            set_lighting_mode(self.mode)
            self.report({'INFO'}, f"Lighting: {self.mode}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Lighting change failed: {e}")
            return {'CANCELLED'}


class BLENDERITE_OT_set_background(bpy.types.Operator):
    """Set background mode"""
    bl_idname = "blenderite.set_background"
    bl_label = "Set Background"
    bl_options = {'REGISTER', 'UNDO'}

    mode: bpy.props.EnumProperty(
        name="Background Mode",
        items=[
            ('WHITE', "White Floor", "Solid white ground plane"),
            ('TRANSPARENT', "Transparent", "Shadow catcher for compositing"),
        ],
        default='WHITE'
    )

    def execute(self, context):
        try:
            set_background_mode(self.mode)
            self.report({'INFO'}, f"Background: {self.mode}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Background change failed: {e}")
            return {'CANCELLED'}


class BLENDERITE_OT_quick_render(bpy.types.Operator):
    """Render the current view"""
    bl_idname = "blenderite.quick_render"
    bl_label = "Quick Render"

    def execute(self, context):
        bpy.ops.render.render('INVOKE_DEFAULT')
        return {'FINISHED'}


class BLENDERITE_OT_show_instructions(bpy.types.Operator):
    """Show Blenderite quick start guide"""
    bl_idname = "blenderite.show_instructions"
    bl_label = "Show Instructions"

    def execute(self, context):
        def draw_popup(self, context):
            layout = self.layout
            layout.label(text="Quick Start Guide", icon='INFO')
            layout.separator()

            box = layout.box()
            box.label(text="1. Click S/M/L to create studio + materials")
            box.label(text="2. Import your CAD model (File > Import)")
            box.label(text="3. Open Asset Browser (Editor Type menu, bottom-left)")
            box.label(text="4. Drag materials from Asset Browser onto model")
            box.label(text="5. Press Numpad 0 to see camera view")
            box.label(text="6. Adjust Lighting/Background as needed")
            box.label(text="7. Press F12 to render!")

            layout.separator()
            box = layout.box()
            box.label(text="Keyboard shortcuts:", icon='KEYBOARD_SHORTCUTS')
            box.label(text="  Numpad 0 = Camera view")
            box.label(text="  Z = Material preview mode")
            box.label(text="  F12 = Render")

            layout.separator()
            layout.label(text="Tip: Delete Reference_Suzanne when done")

        context.window_manager.popup_menu(draw_popup, title="Blenderite", icon='INFO')
        return {'FINISHED'}


# List of all operator classes
OPERATOR_CLASSES = [
    BLENDERITE_OT_create_studio,
    BLENDERITE_OT_create_materials,
    BLENDERITE_OT_create_all,
    BLENDERITE_OT_set_lighting,
    BLENDERITE_OT_set_background,
    BLENDERITE_OT_quick_render,
    BLENDERITE_OT_show_instructions,
]


def register():
    for cls in OPERATOR_CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(OPERATOR_CLASSES):
        bpy.utils.unregister_class(cls)
