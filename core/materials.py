# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender

"""
Materials module - creates the complete material library for product visualisation.
"""

import bpy
import math
from .config import log


def get_or_create_material(name):
    """Get existing material or create new one."""
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name=name)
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
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        if transmission > 0:
            set_transmission(bsdf, transmission)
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
    """Generate a dot pattern image for speaker grill alpha."""
    if name in bpy.data.images:
        return bpy.data.images[name]

    img = bpy.data.images.new(name, width=size, height=size, alpha=True)
    pixels = []
    cell_size = size / grid_size

    for y in range(size):
        for x in range(size):
            cell_x = (x % cell_size) / cell_size
            cell_y = (y % cell_size) / cell_size
            dx = cell_x - 0.5
            dy = cell_y - 0.5
            dist = math.sqrt(dx*dx + dy*dy)

            if dist < dot_radius:
                pixels.extend([0.0, 0.0, 0.0, 0.0])
            else:
                pixels.extend([0.15, 0.15, 0.15, 1.0])

    img.pixels = pixels
    img.pack()
    return img


def create_hex_pattern_image(name="hex_grill_pattern", size=512, hex_radius=0.42, grid_size=12):
    """Generate a hexagonal honeycomb pattern image for mesh grill alpha."""
    if name in bpy.data.images:
        return bpy.data.images[name]

    img = bpy.data.images.new(name, width=size, height=size, alpha=True)
    cell_width = size / grid_size
    cell_height = cell_width * math.sqrt(3) / 2
    pixels = []

    for y in range(size):
        for x in range(size):
            row = int(y / cell_height)
            x_offset = (cell_width / 2) if (row % 2 == 1) else 0
            cell_x = ((x + x_offset) % cell_width) / cell_width - 0.5
            cell_y = (y % cell_height) / cell_height - 0.5
            ax = abs(cell_x) * 2
            ay = abs(cell_y) * 1.15
            hex_dist = max(ax, (ax + ay * math.sqrt(3)) / 2)

            if hex_dist < hex_radius:
                pixels.extend([0.0, 0.0, 0.0, 0.0])
            else:
                pixels.extend([0.12, 0.12, 0.12, 1.0])

    img.pixels = pixels
    img.pack()
    return img


def create_materials():
    """Create the complete material library."""
    log("Creating material library...")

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

    # -------------------------------------------------------------------------
    # PROCEDURAL MATERIALS
    # -------------------------------------------------------------------------

    # --- Brushed Stainless Steel ---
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

    # --- Procedural Walnut Wood ---
    mat = get_or_create_material("Wood_Walnut")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping_color = nodes.new('ShaderNodeMapping')
    noise_color = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mapping_bump = nodes.new('ShaderNodeMapping')
    wave = nodes.new('ShaderNodeTexWave')
    noise_bump = nodes.new('ShaderNodeTexNoise')
    mix_bump = nodes.new('ShaderNodeMix')
    mix_bump.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    mapping_color.inputs['Scale'].default_value = (8.0, 1.0, 1.0)
    noise_color.inputs['Scale'].default_value = 12.0
    noise_color.inputs['Detail'].default_value = 5.0
    noise_color.inputs['Distortion'].default_value = 1.5
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.08, 0.03, 0.01, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.18, 0.08, 0.03, 1)
    mapping_bump.inputs['Scale'].default_value = (1.0, 20.0, 1.0)
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 2.0
    wave.inputs['Detail'].default_value = 3.0
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SAW'
    noise_bump.inputs['Scale'].default_value = 150.0
    noise_bump.inputs['Detail'].default_value = 8.0
    mix_bump.inputs['Factor'].default_value = 0.3
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.02
    bsdf.inputs['Roughness'].default_value = 0.35

    links.new(coord.outputs['Object'], mapping_color.inputs['Vector'])
    links.new(mapping_color.outputs['Vector'], noise_color.inputs['Vector'])
    links.new(noise_color.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(coord.outputs['Object'], mapping_bump.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], wave.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], noise_bump.inputs['Vector'])
    links.new(wave.outputs['Fac'], mix_bump.inputs['A'])
    links.new(noise_bump.outputs['Fac'], mix_bump.inputs['B'])
    links.new(mix_bump.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # --- Procedural Oak Wood ---
    mat = get_or_create_material("Wood_Oak")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping_color = nodes.new('ShaderNodeMapping')
    noise_color = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mapping_bump = nodes.new('ShaderNodeMapping')
    wave = nodes.new('ShaderNodeTexWave')
    noise_bump = nodes.new('ShaderNodeTexNoise')
    mix_bump = nodes.new('ShaderNodeMix')
    mix_bump.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    mapping_color.inputs['Scale'].default_value = (6.0, 1.0, 1.0)
    noise_color.inputs['Scale'].default_value = 8.0
    noise_color.inputs['Detail'].default_value = 4.0
    noise_color.inputs['Distortion'].default_value = 1.0
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.35, 0.22, 0.12, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.55, 0.38, 0.22, 1)
    mapping_bump.inputs['Scale'].default_value = (1.0, 15.0, 1.0)
    wave.inputs['Scale'].default_value = 2.5
    wave.inputs['Distortion'].default_value = 1.5
    wave.inputs['Detail'].default_value = 2.0
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SAW'
    noise_bump.inputs['Scale'].default_value = 120.0
    noise_bump.inputs['Detail'].default_value = 6.0
    mix_bump.inputs['Factor'].default_value = 0.25
    bump.inputs['Strength'].default_value = 0.2
    bump.inputs['Distance'].default_value = 0.015
    bsdf.inputs['Roughness'].default_value = 0.4

    links.new(coord.outputs['Object'], mapping_color.inputs['Vector'])
    links.new(mapping_color.outputs['Vector'], noise_color.inputs['Vector'])
    links.new(noise_color.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(coord.outputs['Object'], mapping_bump.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], wave.inputs['Vector'])
    links.new(mapping_bump.outputs['Vector'], noise_bump.inputs['Vector'])
    links.new(wave.outputs['Fac'], mix_bump.inputs['A'])
    links.new(noise_bump.outputs['Fac'], mix_bump.inputs['B'])
    links.new(mix_bump.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # --- Carrara Marble ---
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

    # --- Textured Rubber Grip ---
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

    # --- Speaker Grill (Perforated Metal) ---
    mat = get_or_create_material("Metal_Speaker_Grill")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    dot_image = create_dot_pattern_image("speaker_grill_dots", 512, 0.38, 20)

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    img_tex = nodes.new('ShaderNodeTexImage')

    img_tex.image = dot_image
    img_tex.extension = 'REPEAT'
    bsdf.inputs['Base Color'].default_value = (0.15, 0.15, 0.15, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.35
    mapping.inputs['Scale'].default_value = (10.0, 10.0, 10.0)

    links.new(coord.outputs['UV'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], img_tex.inputs['Vector'])
    links.new(img_tex.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(img_tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    mat.blend_method = 'CLIP'
    if hasattr(mat, 'shadow_method'):
        mat.shadow_method = 'CLIP'
    if hasattr(mat, 'alpha_threshold'):
        mat.alpha_threshold = 0.5
    mark_asset(mat)

    # --- Translucent Silicone ---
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

    # --- Hexagonal Mesh Grill ---
    mat = get_or_create_material("Metal_Hex_Grill")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    hex_image = create_hex_pattern_image("hex_grill_pattern", 512, 0.42, 14)

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    img_tex = nodes.new('ShaderNodeTexImage')

    img_tex.image = hex_image
    img_tex.extension = 'REPEAT'
    bsdf.inputs['Base Color'].default_value = (0.18, 0.18, 0.18, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.3
    mapping.inputs['Scale'].default_value = (8.0, 8.0, 8.0)

    links.new(coord.outputs['UV'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], img_tex.inputs['Vector'])
    links.new(img_tex.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(img_tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    mat.blend_method = 'CLIP'
    if hasattr(mat, 'shadow_method'):
        mat.shadow_method = 'CLIP'
    if hasattr(mat, 'alpha_threshold'):
        mat.alpha_threshold = 0.5
    mark_asset(mat)

    # --- Woven Fabric ---
    mat = get_or_create_material("Fabric_Woven_Gray")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    wave_warp = nodes.new('ShaderNodeTexWave')
    wave_weft = nodes.new('ShaderNodeTexWave')
    noise_color = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_weave = nodes.new('ShaderNodeMix')
    mix_weave.data_type = 'FLOAT'
    mix_color = nodes.new('ShaderNodeMix')
    mix_color.data_type = 'RGBA'
    bump = nodes.new('ShaderNodeBump')

    mapping.inputs['Scale'].default_value = (15.0, 15.0, 15.0)
    wave_warp.wave_type = 'BANDS'
    wave_warp.bands_direction = 'X'
    wave_warp.wave_profile = 'SIN'
    wave_warp.inputs['Scale'].default_value = 20.0
    wave_warp.inputs['Distortion'].default_value = 0.5
    wave_warp.inputs['Detail'].default_value = 2.0
    wave_weft.wave_type = 'BANDS'
    wave_weft.bands_direction = 'Y'
    wave_weft.wave_profile = 'SIN'
    wave_weft.inputs['Scale'].default_value = 20.0
    wave_weft.inputs['Distortion'].default_value = 0.5
    wave_weft.inputs['Detail'].default_value = 2.0
    noise_color.inputs['Scale'].default_value = 50.0
    noise_color.inputs['Detail'].default_value = 5.0
    ramp.color_ramp.elements[0].position = 0.4
    ramp.color_ramp.elements[0].color = (0.15, 0.15, 0.16, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.25, 0.25, 0.26, 1)
    mix_weave.inputs['Factor'].default_value = 0.5
    bsdf.inputs['Roughness'].default_value = 0.85
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = 0.3
    bump.inputs['Strength'].default_value = 0.15
    bump.inputs['Distance'].default_value = 0.005

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_warp.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_weft.inputs['Vector'])
    links.new(wave_warp.outputs['Fac'], mix_weave.inputs['A'])
    links.new(wave_weft.outputs['Fac'], mix_weave.inputs['B'])
    links.new(mapping.outputs['Vector'], noise_color.inputs['Vector'])
    links.new(noise_color.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], mix_color.inputs['A'])
    links.new(ramp.outputs['Color'], mix_color.inputs['B'])
    links.new(mix_weave.outputs['Result'], mix_color.inputs['Factor'])
    links.new(mix_color.outputs['Result'], bsdf.inputs['Base Color'])
    links.new(mix_weave.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat)

    # --- Canvas Fabric ---
    mat = get_or_create_material("Fabric_Canvas_Natural")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    wave_warp = nodes.new('ShaderNodeTexWave')
    wave_weft = nodes.new('ShaderNodeTexWave')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_weave = nodes.new('ShaderNodeMix')
    mix_weave.data_type = 'FLOAT'
    mix_color = nodes.new('ShaderNodeMix')
    mix_color.data_type = 'RGBA'
    bump = nodes.new('ShaderNodeBump')

    mapping.inputs['Scale'].default_value = (8.0, 8.0, 8.0)
    wave_warp.wave_type = 'BANDS'
    wave_warp.bands_direction = 'X'
    wave_warp.wave_profile = 'SIN'
    wave_warp.inputs['Scale'].default_value = 12.0
    wave_warp.inputs['Distortion'].default_value = 1.0
    wave_warp.inputs['Detail'].default_value = 1.0
    wave_weft.wave_type = 'BANDS'
    wave_weft.bands_direction = 'Y'
    wave_weft.wave_profile = 'SIN'
    wave_weft.inputs['Scale'].default_value = 12.0
    wave_weft.inputs['Distortion'].default_value = 1.0
    wave_weft.inputs['Detail'].default_value = 1.0
    noise.inputs['Scale'].default_value = 80.0
    noise.inputs['Detail'].default_value = 6.0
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

    # Generate previews
    generate_material_previews()

    log(f"Created {len([m for m in bpy.data.materials if m.asset_data])} asset materials")
