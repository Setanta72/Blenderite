# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender
# Core configuration and constants

"""
Configuration module containing templates, constants, and shared settings.
"""

# Template definitions for different product sizes
TEMPLATES = {
    'SMALL': {
        'name': 'Small',
        'description': 'Earbuds, rings, jewellery (macro setup with depth of field)',
        'scale': 0.1,
        'light_power': 0.05,
        'camera_lens': 85,
        'camera_distance': -0.3,
        'floor_size': 1,
        'dof_enabled': True,
        'clip_start': 0.001,
    },
    'MEDIUM': {
        'name': 'Medium',
        'description': 'Kettles, drills, mice (standard product photography)',
        'scale': 1.0,
        'light_power': 1.0,
        'camera_lens': 50,
        'camera_distance': -1.2,
        'floor_size': 10,
        'dof_enabled': False,
        'clip_start': 0.01,
    },
    'LARGE': {
        'name': 'Large',
        'description': 'Furniture, bicycles (wide cyclorama setup)',
        'scale': 10.0,
        'light_power': 25.0,
        'camera_lens': 35,
        'camera_distance': -5.0,
        'floor_size': 20,
        'dof_enabled': False,
        'clip_start': 0.01,
    },
}

# Default template
DEFAULT_TEMPLATE = 'MEDIUM'

# Instructions text shown to users
INSTRUCTIONS_TEXT = """
================================================================================
BLENDERITE - QUICK START GUIDE
================================================================================

WORKFLOW:
1. Run the addon to create your studio setup
2. Import your CAD model (File > Import > your format)
3. Select your model parts in the viewport
4. Open the Asset Browser (bottom panel)
5. Drag materials onto your model parts
6. Adjust lighting using the Blenderite panel (press N)
7. Press F12 to render!

LIGHTING:
- Left Only: Classic product photography lighting
- Right Only: Alternative angle lighting
- Both Sides: Even, shadowless lighting

BACKGROUND:
- White Floor: Solid white ground plane (default)
- Transparent: Shadow catcher for compositing with alpha

TIPS:
- Reference_Suzanne shows material previews - delete when done
- Navigate in the left viewport to reframe your shot
- The camera follows your navigation (lock camera to view)
- Toggle collections in Outliner for more control

MATERIALS INCLUDED:
- Plastics: Rough, Satin, Glossy, Clear, Frosted
- Metals: Aluminium, Steel, Chrome, Anodised colours
- Rubber and Elastomers
- Woods: Walnut, Oak (procedural with grain)
- Fabrics: Woven Gray, Canvas Natural
- Special: Speaker Grill, Hex Mesh Grill

TROUBLESHOOTING:
- No materials visible? Check you're in Material Preview mode (Z key)
- Render too dark? Try "Both Sides" lighting
- Model too big/small? Try a different template size

================================================================================
"""


def log(message):
    """Print a formatted log message to the console."""
    print(f"[BLENDERITE] {message}")
