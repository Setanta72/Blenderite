# SPDX-License-Identifier: GPL-3.0-or-later

bl_info = {
    "name": "Blenderite",
    "author": "Dr B",
    "version": (2, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Blenderite",
    "description": "Product visualisation studio for design students - an open-source alternative to KeyShot",
    "warning": "",
    "doc_url": "",
    "category": "3D View",
}

import bpy
import math

# Import submodules
from . import operators
from . import panels
from .core.config import log


def _on_hdri_strength_update(self, context):
    """Callback when HDRI strength slider changes."""
    world = context.scene.world
    if world and world.use_nodes:
        for node in world.node_tree.nodes:
            if node.type == 'BACKGROUND':
                node.inputs['Strength'].default_value = self.blenderite_hdri_strength
                break


def _on_hdri_rotation_update(self, context):
    """Callback when HDRI rotation property changes."""
    world = context.scene.world
    if world and world.use_nodes:
        mapping = world.node_tree.nodes.get('BLENDERITE_HDRI_Mapping')
        if mapping:
            mapping.inputs['Rotation'].default_value[2] = math.radians(
                self.blenderite_hdri_rotation
            )


def register():
    """Register all Blenderite classes and operators."""
    log("Registering Blenderite addon...")

    # Register operators
    operators.register()

    # Register panels
    panels.register()

    # Register HDRI scene properties
    bpy.types.Scene.blenderite_hdri_rotation = bpy.props.FloatProperty(
        name="HDRI Rotation",
        description="Rotate the HDRI environment map (degrees)",
        default=0.0,
        min=0.0,
        max=360.0,
        update=_on_hdri_rotation_update,
    )
    bpy.types.Scene.blenderite_hdri_strength = bpy.props.FloatProperty(
        name="HDRI Strength",
        description="Brightness of the HDRI environment light",
        default=1.0,
        min=0.0,
        max=10.0,
        soft_min=0.1,
        soft_max=5.0,
        update=_on_hdri_strength_update,
    )
    bpy.types.Scene.blenderite_hdri_bg_visible = bpy.props.BoolProperty(
        name="HDRI Background Visible",
        description="Whether the HDRI is visible as a background image",
        default=True,
    )

    log("Blenderite addon registered successfully")
    log("Open the sidebar (N key) and find the 'Blenderite' tab")


def unregister():
    """Unregister all Blenderite classes and operators."""
    log("Unregistering Blenderite addon...")

    # Remove HDRI scene properties
    if hasattr(bpy.types.Scene, 'blenderite_hdri_rotation'):
        del bpy.types.Scene.blenderite_hdri_rotation
    if hasattr(bpy.types.Scene, 'blenderite_hdri_strength'):
        del bpy.types.Scene.blenderite_hdri_strength
    if hasattr(bpy.types.Scene, 'blenderite_hdri_bg_visible'):
        del bpy.types.Scene.blenderite_hdri_bg_visible

    # Unregister in reverse order
    panels.unregister()
    operators.unregister()

    log("Blenderite addon unregistered")


# Allow running as a script for testing
if __name__ == "__main__":
    register()
