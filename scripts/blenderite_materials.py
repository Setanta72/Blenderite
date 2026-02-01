"""
BLENDERITE MATERIALS - Standalone Material Library Generator
=============================================================

Creates the Blenderite material library without setting up the studio.
Run this script to add/update materials in any Blender file.

Materials are marked as assets and will appear in the Asset Browser.
"""

import bpy
import math
import os

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def log(message):
    """Print status message."""
    print(f"[BLENDERITE MATERIALS] {message}")


def get_or_create_material(name):
    """Get existing material or create new one."""
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
    else:
        # Clear existing nodes for rebuild
        mat.node_tree.nodes.clear()
        mat.use_nodes = True
    return mat


def mark_asset(mat):
    """Mark material as asset for Asset Browser."""
    try:
        mat.asset_mark()
        mat.use_fake_user = True
    except:
        mat.use_fake_user = True


def set_transmission(bsdf, value):
    """Set transmission with version compatibility."""
    for name in ['Transmission', 'Transmission Weight']:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return


def simple_material(name, color, roughness, metallic=0.0, transmission=0.0):
    """Create a simple Principled BSDF material."""
    mat = get_or_create_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    # Get or create Principled BSDF
    bsdf = None
    for node in nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
            break
    if not bsdf:
        bsdf = nodes.new('ShaderNodeBsdfPrincipled')

    # Get or create output
    out = None
    for node in nodes:
        if node.type == 'OUTPUT_MATERIAL':
            out = node
            break
    if not out:
        out = nodes.new('ShaderNodeOutputMaterial')

    # Set properties
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if transmission > 0:
        set_transmission(bsdf, transmission)

    # Connect
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    mark_asset(mat)
    return mat


def generate_material_previews():
    """Generate preview thumbnails for all materials."""
    try:
        for mat in bpy.data.materials:
            if mat.asset_data:
                mat.asset_generate_preview()
        log("Material previews generated")
    except Exception as e:
        log(f"Preview generation note: {e}")


def create_dot_pattern_image(name="speaker_grill_dots", size=512, dot_radius=0.35, grid_size=16):
    """
    Generate a dot pattern image for speaker grill alpha.
    Creates a grid of circular holes on a white background.
    """
    # Check if image already exists
    if name in bpy.data.images:
        return bpy.data.images[name]

    # Create new image
    img = bpy.data.images.new(name, width=size, height=size, alpha=True)

    # Generate pixel data
    pixels = []
    cell_size = size / grid_size

    for y in range(size):
        for x in range(size):
            # Find position within cell (0-1)
            cell_x = (x % cell_size) / cell_size
            cell_y = (y % cell_size) / cell_size

            # Distance from cell center
            dx = cell_x - 0.5
            dy = cell_y - 0.5
            dist = math.sqrt(dx*dx + dy*dy)

            # Inside dot = transparent (hole), outside = opaque (metal)
            if dist < dot_radius:
                # Hole - transparent
                pixels.extend([0.0, 0.0, 0.0, 0.0])
            else:
                # Metal - opaque dark gray
                pixels.extend([0.15, 0.15, 0.15, 1.0])

    img.pixels = pixels
    img.pack()
    return img


def create_hex_pattern_image(name="hex_grill_pattern", size=512, hex_radius=0.42, grid_size=12):
    """
    Generate a hexagonal honeycomb pattern image for mesh grill alpha.
    Creates a grid of hexagonal holes in a honeycomb arrangement.
    """
    # Check if image already exists
    if name in bpy.data.images:
        return bpy.data.images[name]

    # Create new image
    img = bpy.data.images.new(name, width=size, height=size, alpha=True)

    # Hexagon geometry
    # In a honeycomb, hexagons are arranged with every other row offset
    # The vertical spacing is sqrt(3)/2 times the horizontal spacing
    cell_width = size / grid_size
    cell_height = cell_width * math.sqrt(3) / 2

    pixels = []

    for y in range(size):
        for x in range(size):
            # Determine which row we're in
            row = int(y / cell_height)
            # Offset every other row by half a cell width
            x_offset = (cell_width / 2) if (row % 2 == 1) else 0

            # Find position within cell
            cell_x = ((x + x_offset) % cell_width) / cell_width - 0.5
            cell_y = (y % cell_height) / cell_height - 0.5

            # For hexagon test, we use the hex distance formula
            # A hexagon can be approximated by checking distance in a special way
            # Using the "pointy-top" hexagon formula
            ax = abs(cell_x) * 2
            ay = abs(cell_y) * 1.15  # Adjust for aspect ratio

            # Hexagonal distance (approximate)
            hex_dist = max(ax, (ax + ay * math.sqrt(3)) / 2)

            # Inside hexagon = transparent (hole), outside = opaque (metal)
            if hex_dist < hex_radius:
                pixels.extend([0.0, 0.0, 0.0, 0.0])
            else:
                pixels.extend([0.12, 0.12, 0.12, 1.0])

    img.pixels = pixels
    img.pack()
    return img


# ==============================================================================
# MATERIAL CREATION
# ==============================================================================

def create_basic_materials():
    """Create simple single-color materials."""
    log("Creating basic materials...")

    # -------------------------------------------------------------------------
    # PLASTICS
    # -------------------------------------------------------------------------
    simple_material("Plastic_Rough_Black", (0.05, 0.05, 0.05, 1), 0.7)
    simple_material("Plastic_Rough_White", (0.9, 0.9, 0.9, 1), 0.7)
    simple_material("Plastic_Rough_Gray", (0.3, 0.3, 0.3, 1), 0.7)
    simple_material("Plastic_Satin_Black", (0.05, 0.05, 0.05, 1), 0.4)
    simple_material("Plastic_Satin_White", (0.9, 0.9, 0.9, 1), 0.4)
    simple_material("Plastic_Satin_Red", (0.8, 0.1, 0.1, 1), 0.4)
    simple_material("Plastic_Satin_Blue", (0.1, 0.2, 0.8, 1), 0.4)
    simple_material("Plastic_Satin_Green", (0.1, 0.6, 0.2, 1), 0.4)
    simple_material("Plastic_Satin_Orange", (0.9, 0.4, 0.1, 1), 0.4)
    simple_material("Plastic_Glossy_Black", (0.02, 0.02, 0.02, 1), 0.1)
    simple_material("Plastic_Glossy_White", (0.95, 0.95, 0.95, 1), 0.1)
    simple_material("Plastic_Clear", (1.0, 1.0, 1.0, 1), 0.05, transmission=1.0)
    simple_material("Plastic_Frosted", (0.95, 0.95, 0.95, 1), 0.3, transmission=0.8)
    simple_material("Plastic_Smoked", (0.15, 0.15, 0.15, 1), 0.05, transmission=0.9)

    # -------------------------------------------------------------------------
    # METALS
    # -------------------------------------------------------------------------
    simple_material("Metal_Aluminum_Satin", (0.8, 0.8, 0.8, 1), 0.3, metallic=1.0)
    simple_material("Metal_Aluminum_Polished", (0.9, 0.9, 0.9, 1), 0.05, metallic=1.0)
    simple_material("Metal_Anodized_Black", (0.02, 0.02, 0.02, 1), 0.2, metallic=1.0)
    simple_material("Metal_Anodized_Red", (0.6, 0.05, 0.05, 1), 0.2, metallic=1.0)
    simple_material("Metal_Anodized_Blue", (0.05, 0.15, 0.5, 1), 0.2, metallic=1.0)
    simple_material("Metal_Anodized_Gold", (0.7, 0.5, 0.2, 1), 0.2, metallic=1.0)
    simple_material("Metal_Steel_Polished", (0.7, 0.7, 0.7, 1), 0.1, metallic=1.0)
    simple_material("Metal_Steel_Satin", (0.6, 0.6, 0.6, 1), 0.35, metallic=1.0)
    simple_material("Metal_Chrome", (0.95, 0.95, 0.95, 1), 0.02, metallic=1.0)
    simple_material("Metal_Copper", (0.72, 0.45, 0.20, 1), 0.1, metallic=1.0)
    simple_material("Metal_Brass", (0.78, 0.57, 0.11, 1), 0.3, metallic=1.0)
    simple_material("Metal_Gold", (1.0, 0.77, 0.34, 1), 0.05, metallic=1.0)

    # -------------------------------------------------------------------------
    # RUBBER & ELASTOMERS
    # -------------------------------------------------------------------------
    simple_material("Rubber_Soft_Black", (0.02, 0.02, 0.02, 1), 0.9)
    simple_material("Rubber_Soft_Gray", (0.25, 0.25, 0.25, 1), 0.9)
    simple_material("Rubber_TPU_Black", (0.03, 0.03, 0.03, 1), 0.6)
    simple_material("Rubber_TPU_White", (0.85, 0.85, 0.85, 1), 0.6)

    # -------------------------------------------------------------------------
    # CERAMICS & GLASS
    # -------------------------------------------------------------------------
    simple_material("Ceramic_Gloss_White", (0.95, 0.95, 0.95, 1), 0.15)
    simple_material("Ceramic_Gloss_Black", (0.02, 0.02, 0.02, 1), 0.15)
    simple_material("Ceramic_Matte_White", (0.9, 0.9, 0.9, 1), 0.5)
    simple_material("Glass_Clear", (1.0, 1.0, 1.0, 1), 0.0, transmission=1.0)
    simple_material("Glass_Frosted", (0.95, 0.95, 0.95, 1), 0.3, transmission=1.0)


def create_procedural_materials():
    """Create complex procedural materials."""
    log("Creating procedural materials...")

    # -------------------------------------------------------------------------
    # BRUSHED STAINLESS STEEL
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Metal_Brushed_Stainless")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = (0.6, 0.6, 0.6, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    mapping.inputs['Scale'].default_value = (1.0, 50.0, 1.0)
    noise.inputs['Scale'].default_value = 10.0
    noise.inputs['Detail'].default_value = 15.0
    ramp.color_ramp.elements[0].color = (0.3, 0.3, 0.3, 1)
    ramp.color_ramp.elements[1].color = (0.6, 0.6, 0.6, 1)
    bump.inputs['Strength'].default_value = 0.15

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # -------------------------------------------------------------------------
    # WALNUT WOOD (improved with proper grain bump)
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Wood_Walnut")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')

    # Color mapping and noise
    mapping_color = nodes.new('ShaderNodeMapping')
    mapping_color.name = "Mapping_Color"
    noise_color = nodes.new('ShaderNodeTexNoise')
    noise_color.name = "Noise_Color"
    ramp = nodes.new('ShaderNodeValToRGB')

    # Separate wave texture for grain bump
    mapping_bump = nodes.new('ShaderNodeMapping')
    mapping_bump.name = "Mapping_Bump"
    wave = nodes.new('ShaderNodeTexWave')
    noise_bump = nodes.new('ShaderNodeTexNoise')
    noise_bump.name = "Noise_Bump"
    mix_bump = nodes.new('ShaderNodeMix')
    mix_bump.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    # Color settings - stretched along grain
    mapping_color.inputs['Scale'].default_value = (8.0, 1.0, 1.0)
    noise_color.inputs['Scale'].default_value = 12.0
    noise_color.inputs['Detail'].default_value = 5.0
    noise_color.inputs['Distortion'].default_value = 1.5

    # Color ramp for walnut tones
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.08, 0.03, 0.01, 1)  # Dark walnut
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.18, 0.08, 0.03, 1)  # Light walnut

    # Bump settings - wave for grain lines
    mapping_bump.inputs['Scale'].default_value = (1.0, 20.0, 1.0)  # Stretched perpendicular to grain
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 2.0
    wave.inputs['Detail'].default_value = 3.0
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SAW'

    # Fine noise for pores
    noise_bump.inputs['Scale'].default_value = 150.0
    noise_bump.inputs['Detail'].default_value = 8.0

    # Mix wave and noise for combined bump
    mix_bump.inputs['Factor'].default_value = 0.3  # 70% wave, 30% noise

    # Bump strength
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.02

    bsdf.inputs['Roughness'].default_value = 0.35

    # Connect color path
    links.new(coord.outputs['Object'], mapping_color.inputs['Vector'])
    links.new(mapping_color.outputs['Vector'], noise_color.inputs['Vector'])
    links.new(noise_color.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])

    # Connect bump path
    links.new(coord.outputs['Object'], mapping_bump.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], wave.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], noise_bump.inputs['Vector'])
    links.new(wave.outputs['Fac'], mix_bump.inputs['A'])
    links.new(noise_bump.outputs['Fac'], mix_bump.inputs['B'])
    links.new(mix_bump.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # -------------------------------------------------------------------------
    # OAK WOOD (improved with proper grain bump)
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Wood_Oak")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')

    # Color mapping and noise
    mapping_color = nodes.new('ShaderNodeMapping')
    noise_color = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')

    # Separate wave texture for grain bump
    mapping_bump = nodes.new('ShaderNodeMapping')
    wave = nodes.new('ShaderNodeTexWave')
    noise_bump = nodes.new('ShaderNodeTexNoise')
    mix_bump = nodes.new('ShaderNodeMix')
    mix_bump.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    # Color settings
    mapping_color.inputs['Scale'].default_value = (6.0, 1.0, 1.0)
    noise_color.inputs['Scale'].default_value = 8.0
    noise_color.inputs['Detail'].default_value = 4.0
    noise_color.inputs['Distortion'].default_value = 1.0

    # Color ramp for oak tones
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.35, 0.22, 0.12, 1)  # Dark oak
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.55, 0.38, 0.22, 1)  # Light oak

    # Bump settings - wave for grain lines
    mapping_bump.inputs['Scale'].default_value = (1.0, 15.0, 1.0)
    wave.inputs['Scale'].default_value = 2.5
    wave.inputs['Distortion'].default_value = 1.5
    wave.inputs['Detail'].default_value = 2.0
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SAW'

    # Fine noise for texture
    noise_bump.inputs['Scale'].default_value = 120.0
    noise_bump.inputs['Detail'].default_value = 6.0

    # Mix settings
    mix_bump.inputs['Factor'].default_value = 0.25

    # Bump strength
    bump.inputs['Strength'].default_value = 0.2
    bump.inputs['Distance'].default_value = 0.015

    bsdf.inputs['Roughness'].default_value = 0.4

    # Connect color path
    links.new(coord.outputs['Object'], mapping_color.inputs['Vector'])
    links.new(mapping_color.outputs['Vector'], noise_color.inputs['Vector'])
    links.new(noise_color.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])

    # Connect bump path
    links.new(coord.outputs['Object'], mapping_bump.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], wave.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], noise_bump.inputs['Vector'])
    links.new(wave.outputs['Fac'], mix_bump.inputs['A'])
    links.new(noise_bump.outputs['Fac'], mix_bump.inputs['B'])
    links.new(mix_bump.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # -------------------------------------------------------------------------
    # CARRARA MARBLE
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Stone_Marble")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    wave = nodes.new('ShaderNodeTexWave')
    ramp = nodes.new('ShaderNodeValToRGB')

    bsdf.inputs['Roughness'].default_value = 0.05
    noise.inputs['Scale'].default_value = 10.0
    wave.inputs['Scale'].default_value = 2.0
    wave.inputs['Distortion'].default_value = 5.0
    ramp.color_ramp.elements[0].position = 0.4
    ramp.color_ramp.elements[0].color = (0.9, 0.9, 0.9, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.2, 0.2, 0.2, 1)

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Color'], wave.inputs['Vector'])
    links.new(wave.outputs['Color'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # -------------------------------------------------------------------------
    # TEXTURED RUBBER GRIP
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Rubber_Grip_Textured")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = (0.05, 0.05, 0.05, 1)
    bsdf.inputs['Roughness'].default_value = 0.8
    noise.inputs['Scale'].default_value = 1000.0
    noise.inputs['Detail'].default_value = 15.0
    bump.inputs['Strength'].default_value = 0.2

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # -------------------------------------------------------------------------
    # SPEAKER GRILL (Perforated Metal with dot pattern bitmap)
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Metal_Speaker_Grill")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # Generate dot pattern image
    dot_image = create_dot_pattern_image(
        name="speaker_grill_dots",
        size=512,
        dot_radius=0.38,  # Size of holes
        grid_size=20      # Number of holes per row
    )

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    img_tex = nodes.new('ShaderNodeTexImage')

    # Set up image texture
    img_tex.image = dot_image
    img_tex.extension = 'REPEAT'

    # Metal properties
    bsdf.inputs['Base Color'].default_value = (0.15, 0.15, 0.15, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.35

    # Scale the pattern - adjust for object size
    mapping.inputs['Scale'].default_value = (10.0, 10.0, 10.0)

    # Connect nodes
    links.new(coord.outputs['UV'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], img_tex.inputs['Vector'])
    links.new(img_tex.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(img_tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    # Enable alpha clipping (with version compatibility)
    mat.blend_method = 'CLIP'
    if hasattr(mat, 'shadow_method'):
        mat.shadow_method = 'CLIP'
    if hasattr(mat, 'alpha_threshold'):
        mat.alpha_threshold = 0.5

    mark_asset(mat)
    log("Speaker grill created with bitmap dot pattern")

    # -------------------------------------------------------------------------
    # TRANSLUCENT SILICONE
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Rubber_Silicone")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = (0.0, 0.6, 0.8, 1)
    bsdf.inputs['Roughness'].default_value = 0.4
    if 'Subsurface Weight' in bsdf.inputs:
        bsdf.inputs['Subsurface Weight'].default_value = 1.0
        bsdf.inputs['Subsurface Scale'].default_value = 0.05
    elif 'Subsurface' in bsdf.inputs:
        bsdf.inputs['Subsurface'].default_value = 0.5
    noise.inputs['Scale'].default_value = 100.0
    bump.inputs['Strength'].default_value = 0.05

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # -------------------------------------------------------------------------
    # HEXAGONAL MESH GRILL (Honeycomb perforated metal)
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Metal_Hex_Grill")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # Generate hexagonal pattern image
    hex_image = create_hex_pattern_image(
        name="hex_grill_pattern",
        size=512,
        hex_radius=0.42,
        grid_size=14
    )

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    img_tex = nodes.new('ShaderNodeTexImage')

    # Set up image texture
    img_tex.image = hex_image
    img_tex.extension = 'REPEAT'

    # Metal properties - slightly lighter than speaker grill
    bsdf.inputs['Base Color'].default_value = (0.18, 0.18, 0.18, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.3

    # Scale the pattern
    mapping.inputs['Scale'].default_value = (8.0, 8.0, 8.0)

    # Connect nodes
    links.new(coord.outputs['UV'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], img_tex.inputs['Vector'])
    links.new(img_tex.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(img_tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    # Enable alpha clipping
    mat.blend_method = 'CLIP'
    if hasattr(mat, 'shadow_method'):
        mat.shadow_method = 'CLIP'
    if hasattr(mat, 'alpha_threshold'):
        mat.alpha_threshold = 0.5

    mark_asset(mat)
    log("Hexagonal mesh grill created")

    # -------------------------------------------------------------------------
    # WOVEN FABRIC (Procedural cotton/linen weave)
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Fabric_Woven_Gray")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')

    # Mapping for overall scale
    mapping = nodes.new('ShaderNodeMapping')

    # Two wave textures for warp and weft threads
    wave_warp = nodes.new('ShaderNodeTexWave')
    wave_warp.name = "Wave_Warp"
    wave_weft = nodes.new('ShaderNodeTexWave')
    wave_weft.name = "Wave_Weft"

    # Noise for fiber variation
    noise_fiber = nodes.new('ShaderNodeTexNoise')
    noise_color = nodes.new('ShaderNodeTexNoise')

    # Color ramp for thread color variation
    ramp = nodes.new('ShaderNodeValToRGB')

    # Mix nodes for combining weave pattern
    mix_weave = nodes.new('ShaderNodeMix')
    mix_weave.data_type = 'FLOAT'
    mix_color = nodes.new('ShaderNodeMix')
    mix_color.data_type = 'RGBA'

    # Bump node
    bump = nodes.new('ShaderNodeBump')

    # Overall scale
    mapping.inputs['Scale'].default_value = (15.0, 15.0, 15.0)

    # Warp threads (vertical)
    wave_warp.wave_type = 'BANDS'
    wave_warp.bands_direction = 'X'
    wave_warp.wave_profile = 'SIN'
    wave_warp.inputs['Scale'].default_value = 20.0
    wave_warp.inputs['Distortion'].default_value = 0.5
    wave_warp.inputs['Detail'].default_value = 2.0

    # Weft threads (horizontal)
    wave_weft.wave_type = 'BANDS'
    wave_weft.bands_direction = 'Y'
    wave_weft.wave_profile = 'SIN'
    wave_weft.inputs['Scale'].default_value = 20.0
    wave_weft.inputs['Distortion'].default_value = 0.5
    wave_weft.inputs['Detail'].default_value = 2.0

    # Fiber noise (fine detail)
    noise_fiber.inputs['Scale'].default_value = 500.0
    noise_fiber.inputs['Detail'].default_value = 10.0

    # Color variation noise
    noise_color.inputs['Scale'].default_value = 50.0
    noise_color.inputs['Detail'].default_value = 5.0

    # Color ramp - gray fabric tones
    ramp.color_ramp.elements[0].position = 0.4
    ramp.color_ramp.elements[0].color = (0.15, 0.15, 0.16, 1)  # Dark gray
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.25, 0.25, 0.26, 1)  # Light gray

    # Weave mix factor
    mix_weave.inputs['Factor'].default_value = 0.5

    # Fabric properties
    bsdf.inputs['Roughness'].default_value = 0.85
    bsdf.inputs['Sheen Weight'].default_value = 0.3 if 'Sheen Weight' in bsdf.inputs else 0
    bump.inputs['Strength'].default_value = 0.15
    bump.inputs['Distance'].default_value = 0.005

    # Connect mapping
    links.new(coord.outputs['Object'], mapping.inputs['Vector'])

    # Connect wave textures
    links.new(mapping.outputs['Vector'], wave_warp.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_weft.inputs['Vector'])

    # Mix warp and weft for weave pattern
    links.new(wave_warp.outputs['Fac'], mix_weave.inputs['A'])
    links.new(wave_weft.outputs['Fac'], mix_weave.inputs['B'])

    # Color variation
    links.new(mapping.outputs['Vector'], noise_color.inputs['Vector'])
    links.new(noise_color.outputs['Fac'], ramp.inputs['Fac'])

    # Fiber noise
    links.new(mapping.outputs['Vector'], noise_fiber.inputs['Vector'])

    # Mix color with slight variation from weave
    links.new(ramp.outputs['Color'], mix_color.inputs['A'])
    links.new(ramp.outputs['Color'], mix_color.inputs['B'])
    links.new(mix_weave.outputs['Result'], mix_color.inputs['Factor'])

    # Connect to shader
    links.new(mix_color.outputs['Result'], bsdf.inputs['Base Color'])

    # Bump from weave pattern combined with fiber noise
    links.new(mix_weave.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)
    log("Woven fabric material created")

    # -------------------------------------------------------------------------
    # FABRIC CANVAS (Heavier weave with coarse texture)
    # -------------------------------------------------------------------------
    mat = get_or_create_material("Fabric_Canvas_Natural")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')

    # Coarser wave textures for canvas weave
    wave_warp = nodes.new('ShaderNodeTexWave')
    wave_weft = nodes.new('ShaderNodeTexWave')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_weave = nodes.new('ShaderNodeMix')
    mix_weave.data_type = 'FLOAT'
    mix_color = nodes.new('ShaderNodeMix')
    mix_color.data_type = 'RGBA'
    bump = nodes.new('ShaderNodeBump')

    # Coarser scale for canvas
    mapping.inputs['Scale'].default_value = (8.0, 8.0, 8.0)

    # Warp threads - coarser than fine fabric
    wave_warp.wave_type = 'BANDS'
    wave_warp.bands_direction = 'X'
    wave_warp.wave_profile = 'SIN'
    wave_warp.inputs['Scale'].default_value = 12.0
    wave_warp.inputs['Distortion'].default_value = 1.0
    wave_warp.inputs['Detail'].default_value = 1.0

    # Weft threads
    wave_weft.wave_type = 'BANDS'
    wave_weft.bands_direction = 'Y'
    wave_weft.wave_profile = 'SIN'
    wave_weft.inputs['Scale'].default_value = 12.0
    wave_weft.inputs['Distortion'].default_value = 1.0
    wave_weft.inputs['Detail'].default_value = 1.0

    # Fiber noise for texture variation
    noise.inputs['Scale'].default_value = 80.0
    noise.inputs['Detail'].default_value = 6.0

    # Natural canvas colors
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.50, 0.45, 0.35, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.65, 0.58, 0.45, 1)

    mix_weave.inputs['Factor'].default_value = 0.5
    bsdf.inputs['Roughness'].default_value = 0.95
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = 0.2
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.01

    # Connections
    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_warp.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_weft.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    links.new(wave_warp.outputs['Fac'], mix_weave.inputs['A'])
    links.new(wave_weft.outputs['Fac'], mix_weave.inputs['B'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], mix_color.inputs['A'])
    links.new(ramp.outputs['Color'], mix_color.inputs['B'])
    links.new(mix_weave.outputs['Result'], mix_color.inputs['Factor'])
    links.new(mix_color.outputs['Result'], bsdf.inputs['Base Color'])
    links.new(mix_weave.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    mark_asset(mat)
    log("Canvas fabric material created")


# ==============================================================================
# MAIN
# ==============================================================================

def create_all_materials():
    """Create the complete material library."""
    log("=" * 50)
    log("Creating Blenderite Material Library...")
    log("=" * 50)

    create_basic_materials()
    create_procedural_materials()
    generate_material_previews()

    asset_count = len([m for m in bpy.data.materials if m.asset_data])
    log("=" * 50)
    log(f"Created {asset_count} asset materials")
    log("Materials are available in the Asset Browser")
    log("=" * 50)


# Run it!
if __name__ == "__main__":
    create_all_materials()
