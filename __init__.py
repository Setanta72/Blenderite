# SPDX-License-Identifier: GPL-3.0-or-later

bl_info = {
    "name": "Blenderite",
    "author": "Dr B",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Blenderite",
    "description": "Product visualisation studio for design students - an open-source alternative to KeyShot",
    "warning": "",
    "doc_url": "",
    "category": "3D View",
}

import bpy

# Import submodules
from . import operators
from . import panels
from .core.config import log


def register():
    """Register all Blenderite classes and operators."""
    log("Registering Blenderite addon...")

    # Register operators
    operators.register()

    # Register panels
    panels.register()

    log("Blenderite addon registered successfully")
    log("Open the sidebar (N key) and find the 'Blenderite' tab")


def unregister():
    """Unregister all Blenderite classes and operators."""
    log("Unregistering Blenderite addon...")

    # Unregister in reverse order
    panels.unregister()
    operators.unregister()

    log("Blenderite addon unregistered")


# Allow running as a script for testing
if __name__ == "__main__":
    register()
