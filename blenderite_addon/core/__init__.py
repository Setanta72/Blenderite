# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender

"""
Core module containing studio setup, materials, and configuration.
"""

from .config import TEMPLATES, DEFAULT_TEMPLATE, INSTRUCTIONS_TEXT, log
from .studio import (
    cleanup_scene,
    setup_render,
    create_studio,
    setup_workspace,
    set_lighting_mode,
    set_background_mode,
)
from .materials import create_materials
