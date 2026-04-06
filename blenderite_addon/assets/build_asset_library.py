#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite v2 - Asset Library Generator
#
# Run this script inside Blender to generate blenderite_assets.blend
# Usage: Blender --background --python build_asset_library.py
#        or open in Blender's Text Editor and press Run Script
#
# The generated .blend file contains all materials and props marked as
# assets with catalog assignments, ready for the Asset Browser.

import bpy
import bmesh
import math
import os

# ---------------------------------------------------------------------------
# CATALOG UUIDs (must match blender_assets.cats.txt)
# ---------------------------------------------------------------------------
CATALOGS = {
    'plastics_solid':       '406f3273-2a20-4185-b370-e12fcc6a3407',
    'plastics_scratched':   'f0249d38-0469-463f-a98e-574b54de0e34',
    'plastics_edm':         'c8eee6e3-5352-4a23-9d33-4c69dc7ac423',
    'plastics_soft_touch':  '6b7fc9dd-834e-4088-b10d-75bf6cf1d288',
    'plastics_transparent': '891cb229-ec46-444c-bf86-33b3e4949794',
    'metals_aluminum':      '858d75a5-0993-4707-8c2a-54b3dede46d1',
    'metals_steel':         'cd8cde76-5007-4426-96e2-2f62d2f263c6',
    'metals_anodized':      '03637eeb-9eed-4932-82c3-3557f28dc024',
    'metals_precious':      '6658defb-c2b9-4ec4-a873-273ba0587f9d',
    'metals_brushed':       '986c0013-6dcf-473e-a391-85ab0f13f785',
    'rubber':               'a80c9876-7ed6-44ae-b229-fd1f3dc3f4e2',
    'wood':                 'e75d2760-23f4-492a-b83d-16f1b9e9a690',
    'fabric':               '03eb1871-d605-48be-9b2f-af30a6b04f19',
    'ceramics_glass':       'cd103ecb-516d-4c7e-8cdf-80dea245fe60',
    'concrete_stone':       'cb820e15-8872-455e-8853-754fff0d8172',
    'emissive':             'fc4b2b50-097e-4da9-9c9f-aee8c505d5ce',
    'grips':                '0cf8ba1f-8eed-40ef-8ab2-fb9598f44db5',
    'pbr_photo':            '753e1a4b-d17b-486c-8e51-5e8027b27a61',
    'props_fasteners':      '619ef651-a2ee-4f7a-8910-556dc7083b2c',
    'props_controls':       '0dd7d3b9-0a55-4f6c-81b0-59c48b496818',
    'props_electronics':    '331ef0a4-ee53-4a70-b32c-89ee74b74a56',
    'props_context':        '3092a6b9-58a4-4736-8cf3-da1979e5edac',
    'props_human':          'c88d8a61-5f27-48ab-978c-c1263dd64b88',
}


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
def mark_asset(data_block, catalog_key, description="", tags=None):
    """Mark a data block as an asset and assign it to a catalog."""
    data_block.asset_mark()
    data_block.asset_data.catalog_id = CATALOGS[catalog_key]
    if description:
        data_block.asset_data.description = description
    if tags:
        for tag in tags:
            data_block.asset_data.tags.new(tag)
    data_block.use_fake_user = True


def new_material(name):
    """Create a fresh material with nodes enabled."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    return mat


def get_bsdf(mat):
    """Get the Principled BSDF node from a material."""
    return mat.node_tree.nodes.get("Principled BSDF")


def set_transmission(bsdf, value):
    """Version-safe transmission setting."""
    for n in ['Transmission Weight', 'Transmission']:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def set_subsurface(bsdf, weight, scale=0.05):
    """Version-safe subsurface setting."""
    if 'Subsurface Weight' in bsdf.inputs:
        bsdf.inputs['Subsurface Weight'].default_value = weight
        if 'Subsurface Scale' in bsdf.inputs:
            bsdf.inputs['Subsurface Scale'].default_value = scale
    elif 'Subsurface' in bsdf.inputs:
        bsdf.inputs['Subsurface'].default_value = weight


def set_sheen(bsdf, weight, tint=0.0):
    """Version-safe sheen setting."""
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = weight
        try:
            bsdf.inputs['Sheen Tint'].default_value = (tint, tint, tint, 1)
        except Exception:
            try:
                bsdf.inputs['Sheen Tint'].default_value = tint
            except Exception:
                pass


def simple_material(name, color, roughness, metallic=0.0, catalog='plastics_solid',
                    transmission=0.0, description="", tags=None):
    """Create a simple Principled BSDF material and mark as asset."""
    mat = new_material(name)
    bsdf = get_bsdf(mat)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        if transmission > 0:
            set_transmission(bsdf, transmission)
    mark_asset(mat, catalog, description, tags)
    return mat


# ---------------------------------------------------------------------------
# MATERIAL LIBRARY
# ---------------------------------------------------------------------------
def create_all_materials():
    """Create the complete expanded material library."""
    print("Creating materials...")

    # ===== PLASTICS - SOLID =====
    simple_material("Plastic_Rough_Black", (0.05, 0.05, 0.05, 1), 0.7,
                    catalog='plastics_solid', description="Matte black plastic",
                    tags=['plastic', 'matte', 'black'])
    simple_material("Plastic_Rough_White", (0.9, 0.9, 0.9, 1), 0.7,
                    catalog='plastics_solid', description="Matte white plastic",
                    tags=['plastic', 'matte', 'white'])
    simple_material("Plastic_Rough_Gray", (0.3, 0.3, 0.3, 1), 0.7,
                    catalog='plastics_solid', description="Matte grey plastic",
                    tags=['plastic', 'matte', 'gray'])
    simple_material("Plastic_Rough_Red", (0.6, 0.08, 0.08, 1), 0.7,
                    catalog='plastics_solid', description="Matte red plastic",
                    tags=['plastic', 'matte', 'red'])
    simple_material("Plastic_Rough_Blue", (0.08, 0.15, 0.5, 1), 0.7,
                    catalog='plastics_solid', description="Matte blue plastic",
                    tags=['plastic', 'matte', 'blue'])
    simple_material("Plastic_Satin_Black", (0.05, 0.05, 0.05, 1), 0.4,
                    catalog='plastics_solid', description="Satin black plastic",
                    tags=['plastic', 'satin', 'black'])
    simple_material("Plastic_Satin_White", (0.9, 0.9, 0.9, 1), 0.4,
                    catalog='plastics_solid', description="Satin white plastic",
                    tags=['plastic', 'satin', 'white'])
    simple_material("Plastic_Satin_Red", (0.8, 0.1, 0.1, 1), 0.4,
                    catalog='plastics_solid', description="Satin red plastic",
                    tags=['plastic', 'satin', 'red'])
    simple_material("Plastic_Satin_Blue", (0.1, 0.2, 0.8, 1), 0.4,
                    catalog='plastics_solid', description="Satin blue plastic",
                    tags=['plastic', 'satin', 'blue'])
    simple_material("Plastic_Satin_Green", (0.1, 0.6, 0.2, 1), 0.4,
                    catalog='plastics_solid', description="Satin green plastic",
                    tags=['plastic', 'satin', 'green'])
    simple_material("Plastic_Satin_Orange", (0.9, 0.4, 0.1, 1), 0.4,
                    catalog='plastics_solid', description="Satin orange plastic",
                    tags=['plastic', 'satin', 'orange'])
    simple_material("Plastic_Satin_Yellow", (0.9, 0.8, 0.1, 1), 0.4,
                    catalog='plastics_solid', description="Satin yellow plastic",
                    tags=['plastic', 'satin', 'yellow'])
    simple_material("Plastic_Satin_Purple", (0.4, 0.1, 0.6, 1), 0.4,
                    catalog='plastics_solid', description="Satin purple plastic",
                    tags=['plastic', 'satin', 'purple'])
    simple_material("Plastic_Satin_Teal", (0.1, 0.5, 0.5, 1), 0.4,
                    catalog='plastics_solid', description="Satin teal plastic",
                    tags=['plastic', 'satin', 'teal'])
    simple_material("Plastic_Satin_Pink", (0.85, 0.3, 0.5, 1), 0.4,
                    catalog='plastics_solid', description="Satin pink plastic",
                    tags=['plastic', 'satin', 'pink'])
    simple_material("Plastic_Glossy_Black", (0.02, 0.02, 0.02, 1), 0.1,
                    catalog='plastics_solid', description="High-gloss piano black",
                    tags=['plastic', 'glossy', 'black'])
    simple_material("Plastic_Glossy_White", (0.95, 0.95, 0.95, 1), 0.1,
                    catalog='plastics_solid', description="High-gloss white",
                    tags=['plastic', 'glossy', 'white'])
    simple_material("Plastic_Glossy_Red", (0.7, 0.05, 0.05, 1), 0.1,
                    catalog='plastics_solid', description="High-gloss red",
                    tags=['plastic', 'glossy', 'red'])

    # ===== PLASTICS - TRANSPARENT =====
    simple_material("Plastic_Clear", (1.0, 1.0, 1.0, 1), 0.05,
                    catalog='plastics_transparent', transmission=1.0,
                    description="Clear transparent plastic",
                    tags=['plastic', 'clear', 'transparent'])
    simple_material("Plastic_Frosted", (0.95, 0.95, 0.95, 1), 0.3,
                    catalog='plastics_transparent', transmission=0.8,
                    description="Frosted translucent plastic",
                    tags=['plastic', 'frosted', 'translucent'])
    simple_material("Plastic_Smoked", (0.15, 0.15, 0.15, 1), 0.05,
                    catalog='plastics_transparent', transmission=0.9,
                    description="Smoked dark transparent plastic",
                    tags=['plastic', 'smoked', 'transparent'])
    simple_material("Plastic_Tinted_Blue", (0.1, 0.2, 0.5, 1), 0.05,
                    catalog='plastics_transparent', transmission=0.85,
                    description="Blue tinted transparent plastic",
                    tags=['plastic', 'tinted', 'blue', 'transparent'])
    simple_material("Plastic_Tinted_Green", (0.1, 0.4, 0.15, 1), 0.05,
                    catalog='plastics_transparent', transmission=0.85,
                    description="Green tinted transparent plastic",
                    tags=['plastic', 'tinted', 'green', 'transparent'])
    simple_material("Plastic_Tinted_Orange", (0.5, 0.2, 0.05, 1), 0.05,
                    catalog='plastics_transparent', transmission=0.85,
                    description="Orange tinted transparent plastic",
                    tags=['plastic', 'tinted', 'orange', 'transparent'])

    # ===== PLASTICS - SCRATCHED =====
    _create_scratched_plastic("Plastic_Scratched_Black", (0.02, 0.02, 0.02, 1),
                              "Scratched glossy black plastic", ['plastic', 'scratched', 'black'])
    _create_scratched_plastic("Plastic_Scratched_White", (0.92, 0.92, 0.92, 1),
                              "Scratched glossy white plastic", ['plastic', 'scratched', 'white'])
    _create_scratched_plastic("Plastic_Scratched_Gray", (0.3, 0.3, 0.3, 1),
                              "Scratched glossy grey plastic", ['plastic', 'scratched', 'gray'])

    # ===== PLASTICS - EDM / SPARK ERODED =====
    _create_edm_plastic("Plastic_EDM_Fine", 150.0, 300.0, 0.55, 0.15,
                        "Fine EDM texture (VDI 24-27)", ['plastic', 'edm', 'fine', 'mould'])
    _create_edm_plastic("Plastic_EDM_Medium", 80.0, 200.0, 0.7, 0.25,
                        "Medium EDM texture (VDI 30-33)", ['plastic', 'edm', 'medium', 'mould'])
    _create_edm_plastic("Plastic_EDM_Coarse", 40.0, 120.0, 0.85, 0.4,
                        "Coarse EDM texture (VDI 36-39)", ['plastic', 'edm', 'coarse', 'mould'])

    # ===== PLASTICS - SOFT TOUCH =====
    _create_soft_touch("Plastic_SoftTouch_Black", (0.02, 0.02, 0.02, 1),
                       "Soft-touch coating, black", ['plastic', 'soft-touch', 'black'])
    _create_soft_touch("Plastic_SoftTouch_Gray", (0.2, 0.2, 0.2, 1),
                       "Soft-touch coating, dark grey", ['plastic', 'soft-touch', 'gray'])
    _create_soft_touch("Plastic_SoftTouch_Navy", (0.02, 0.05, 0.15, 1),
                       "Soft-touch coating, navy", ['plastic', 'soft-touch', 'navy'])

    # ===== METALS - ALUMINUM =====
    simple_material("Metal_Aluminum_Satin", (0.8, 0.8, 0.8, 1), 0.3, metallic=1.0,
                    catalog='metals_aluminum', description="Satin aluminium",
                    tags=['metal', 'aluminum', 'satin'])
    simple_material("Metal_Aluminum_Polished", (0.9, 0.9, 0.9, 1), 0.05, metallic=1.0,
                    catalog='metals_aluminum', description="Mirror-polished aluminium",
                    tags=['metal', 'aluminum', 'polished'])
    simple_material("Metal_Aluminum_Bead_Blasted", (0.75, 0.75, 0.75, 1), 0.5, metallic=1.0,
                    catalog='metals_aluminum', description="Bead-blasted aluminium",
                    tags=['metal', 'aluminum', 'bead-blasted'])

    # ===== METALS - ANODIZED =====
    for colour_name, colour in [("Black", (0.02, 0.02, 0.02, 1)),
                                 ("Red", (0.6, 0.05, 0.05, 1)),
                                 ("Blue", (0.05, 0.15, 0.5, 1)),
                                 ("Gold", (0.7, 0.5, 0.2, 1)),
                                 ("Green", (0.05, 0.35, 0.1, 1)),
                                 ("Purple", (0.3, 0.05, 0.4, 1)),
                                 ("Orange", (0.75, 0.3, 0.05, 1)),
                                 ("Silver", (0.7, 0.7, 0.72, 1))]:
        simple_material(f"Metal_Anodized_{colour_name}", colour, 0.2, metallic=1.0,
                        catalog='metals_anodized',
                        description=f"Anodized aluminium, {colour_name.lower()}",
                        tags=['metal', 'anodized', colour_name.lower()])

    # ===== METALS - STEEL =====
    simple_material("Metal_Steel_Polished", (0.7, 0.7, 0.7, 1), 0.1, metallic=1.0,
                    catalog='metals_steel', description="Polished stainless steel",
                    tags=['metal', 'steel', 'polished'])
    simple_material("Metal_Steel_Satin", (0.6, 0.6, 0.6, 1), 0.35, metallic=1.0,
                    catalog='metals_steel', description="Satin stainless steel",
                    tags=['metal', 'steel', 'satin'])
    simple_material("Metal_Chrome", (0.95, 0.95, 0.95, 1), 0.02, metallic=1.0,
                    catalog='metals_steel', description="Chrome plating",
                    tags=['metal', 'chrome', 'plated'])
    simple_material("Metal_Nickel_Satin", (0.65, 0.63, 0.6, 1), 0.25, metallic=1.0,
                    catalog='metals_steel', description="Satin nickel",
                    tags=['metal', 'nickel', 'satin'])
    simple_material("Metal_Titanium", (0.55, 0.53, 0.5, 1), 0.3, metallic=1.0,
                    catalog='metals_steel', description="Titanium, natural",
                    tags=['metal', 'titanium'])

    # ===== METALS - BRUSHED =====
    _create_brushed_metal("Metal_Brushed_Stainless", (0.6, 0.6, 0.6, 1),
                          "Brushed stainless steel", ['metal', 'brushed', 'stainless'])
    _create_brushed_metal("Metal_Brushed_Aluminum", (0.78, 0.78, 0.78, 1),
                          "Brushed aluminium", ['metal', 'brushed', 'aluminum'])
    _create_brushed_metal("Metal_Brushed_Black", (0.05, 0.05, 0.05, 1),
                          "Brushed black (PVD coated)", ['metal', 'brushed', 'black'])

    # ===== METALS - PRECIOUS =====
    simple_material("Metal_Copper", (0.72, 0.45, 0.20, 1), 0.1, metallic=1.0,
                    catalog='metals_precious', description="Polished copper",
                    tags=['metal', 'copper'])
    simple_material("Metal_Brass", (0.78, 0.57, 0.11, 1), 0.3, metallic=1.0,
                    catalog='metals_precious', description="Satin brass",
                    tags=['metal', 'brass'])
    simple_material("Metal_Gold", (1.0, 0.77, 0.34, 1), 0.05, metallic=1.0,
                    catalog='metals_precious', description="Polished gold",
                    tags=['metal', 'gold'])
    simple_material("Metal_Rose_Gold", (0.76, 0.46, 0.40, 1), 0.1, metallic=1.0,
                    catalog='metals_precious', description="Rose gold",
                    tags=['metal', 'rose gold'])
    simple_material("Metal_Bronze", (0.55, 0.35, 0.17, 1), 0.35, metallic=1.0,
                    catalog='metals_precious', description="Aged bronze",
                    tags=['metal', 'bronze'])

    # ===== RUBBER & ELASTOMERS =====
    simple_material("Rubber_Soft_Black", (0.02, 0.02, 0.02, 1), 0.9,
                    catalog='rubber', description="Soft black rubber",
                    tags=['rubber', 'soft', 'black'])
    simple_material("Rubber_Soft_Gray", (0.25, 0.25, 0.25, 1), 0.9,
                    catalog='rubber', description="Soft grey rubber",
                    tags=['rubber', 'soft', 'gray'])
    simple_material("Rubber_TPU_Black", (0.03, 0.03, 0.03, 1), 0.6,
                    catalog='rubber', description="TPU black",
                    tags=['rubber', 'tpu', 'black'])
    simple_material("Rubber_TPU_White", (0.85, 0.85, 0.85, 1), 0.6,
                    catalog='rubber', description="TPU white",
                    tags=['rubber', 'tpu', 'white'])
    _create_silicone("Rubber_Silicone_Blue", (0.0, 0.6, 0.8, 1),
                     "Translucent blue silicone", ['rubber', 'silicone', 'blue'])
    _create_silicone("Rubber_Silicone_White", (0.9, 0.9, 0.9, 1),
                     "Translucent white silicone", ['rubber', 'silicone', 'white'])
    _create_silicone("Rubber_Silicone_Red", (0.7, 0.1, 0.1, 1),
                     "Translucent red silicone", ['rubber', 'silicone', 'red'])

    # ===== CERAMICS & GLASS =====
    simple_material("Ceramic_Gloss_White", (0.95, 0.95, 0.95, 1), 0.15,
                    catalog='ceramics_glass', description="Glossy white ceramic",
                    tags=['ceramic', 'glossy', 'white'])
    simple_material("Ceramic_Gloss_Black", (0.02, 0.02, 0.02, 1), 0.15,
                    catalog='ceramics_glass', description="Glossy black ceramic",
                    tags=['ceramic', 'glossy', 'black'])
    simple_material("Ceramic_Matte_White", (0.9, 0.9, 0.9, 1), 0.5,
                    catalog='ceramics_glass', description="Matte white ceramic",
                    tags=['ceramic', 'matte', 'white'])
    simple_material("Glass_Clear", (1.0, 1.0, 1.0, 1), 0.0,
                    catalog='ceramics_glass', transmission=1.0,
                    description="Clear glass", tags=['glass', 'clear'])
    simple_material("Glass_Frosted", (0.95, 0.95, 0.95, 1), 0.3,
                    catalog='ceramics_glass', transmission=1.0,
                    description="Frosted glass", tags=['glass', 'frosted'])
    simple_material("Glass_Tinted_Gray", (0.3, 0.3, 0.3, 1), 0.0,
                    catalog='ceramics_glass', transmission=0.92,
                    description="Tinted grey glass", tags=['glass', 'tinted', 'gray'])
    simple_material("Glass_Gorilla", (0.98, 0.98, 0.98, 1), 0.02,
                    catalog='ceramics_glass', transmission=1.0,
                    description="Gorilla Glass (screen cover)", tags=['glass', 'screen', 'gorilla'])

    # ===== WOOD =====
    _create_wood("Wood_Walnut", (0.08, 0.03, 0.01, 1), (0.18, 0.08, 0.03, 1),
                 "Natural walnut veneer", ['wood', 'walnut', 'dark'])
    _create_wood("Wood_Oak", (0.35, 0.22, 0.12, 1), (0.55, 0.38, 0.22, 1),
                 "Natural oak veneer", ['wood', 'oak', 'light'])
    _create_wood("Wood_Maple", (0.55, 0.42, 0.28, 1), (0.72, 0.58, 0.40, 1),
                 "Light maple veneer", ['wood', 'maple', 'light'])
    _create_wood("Wood_Cherry", (0.28, 0.10, 0.05, 1), (0.45, 0.18, 0.08, 1),
                 "Cherry veneer", ['wood', 'cherry'])
    _create_wood("Wood_Ash_Blonde", (0.55, 0.48, 0.38, 1), (0.70, 0.62, 0.50, 1),
                 "Blonde ash veneer", ['wood', 'ash', 'blonde'])
    _create_wood("Wood_Bamboo", (0.62, 0.50, 0.30, 1), (0.75, 0.60, 0.38, 1),
                 "Bamboo laminate", ['wood', 'bamboo'])
    _create_cork("Cork_Natural", "Natural cork sheet", ['cork', 'natural'])

    # ===== FABRIC =====
    _create_woven_fabric("Fabric_Woven_Gray", (0.15, 0.15, 0.16, 1), (0.25, 0.25, 0.26, 1),
                         "Woven grey fabric", ['fabric', 'woven', 'gray'])
    _create_woven_fabric("Fabric_Woven_Black", (0.03, 0.03, 0.03, 1), (0.08, 0.08, 0.08, 1),
                         "Woven black fabric", ['fabric', 'woven', 'black'])
    _create_canvas_fabric("Fabric_Canvas_Natural", (0.50, 0.45, 0.35, 1), (0.65, 0.58, 0.45, 1),
                          "Natural canvas", ['fabric', 'canvas', 'natural'])
    _create_canvas_fabric("Fabric_Canvas_Gray", (0.25, 0.25, 0.25, 1), (0.35, 0.35, 0.35, 1),
                          "Grey canvas", ['fabric', 'canvas', 'gray'])
    _create_felt("Fabric_Felt_Gray", (0.35, 0.35, 0.35, 1),
                 "Grey felt", ['fabric', 'felt', 'gray'])
    _create_felt("Fabric_Felt_Charcoal", (0.08, 0.08, 0.08, 1),
                 "Charcoal felt", ['fabric', 'felt', 'charcoal'])
    _create_mesh_fabric("Fabric_Mesh_Black", "Black mesh fabric (speaker cloth)",
                        ['fabric', 'mesh', 'black'])

    # ===== CONCRETE & STONE =====
    _create_concrete("Concrete_Smooth", 3.0, 80.0, 0.85, 0.2,
                     "Smooth cast concrete", ['concrete', 'smooth'])
    _create_concrete("Concrete_Raw", 4.0, 100.0, 0.92, 0.35,
                     "Raw exposed concrete", ['concrete', 'raw'])
    _create_marble("Stone_Marble_White", (0.9, 0.9, 0.9, 1), (0.2, 0.2, 0.2, 1),
                   "Carrara white marble", ['stone', 'marble', 'white'])
    _create_marble("Stone_Marble_Black", (0.05, 0.05, 0.05, 1), (0.3, 0.3, 0.25, 1),
                   "Nero Marquina black marble", ['stone', 'marble', 'black'])
    _create_terrazzo("Stone_Terrazzo_White", "White terrazzo", ['stone', 'terrazzo', 'white'])

    # ===== GRIPS & TEXTURES =====
    _create_grip_textured("Rubber_Grip_Textured", (0.05, 0.05, 0.05, 1),
                          "Fine stipple grip texture", ['rubber', 'grip', 'textured'])
    _create_diamond_knurl("Rubber_Grip_Diamond", "Diamond knurl grip pattern",
                          ['rubber', 'grip', 'knurl', 'diamond'])
    _create_carbon_fibre("Carbon_Fibre_Gloss", "Glossy carbon fibre weave",
                         ['carbon', 'fibre', 'glossy'])
    _create_carbon_fibre_matte("Carbon_Fibre_Matte", "Matte carbon fibre weave",
                               ['carbon', 'fibre', 'matte'])
    _create_leather("Leather_Black", (0.03, 0.03, 0.03, 1),
                    "Black leather", ['leather', 'black'])
    _create_leather("Leather_Brown", (0.18, 0.10, 0.05, 1),
                    "Brown leather", ['leather', 'brown'])
    _create_leather("Leather_Tan", (0.45, 0.30, 0.18, 1),
                    "Tan leather", ['leather', 'tan'])

    # ===== EMISSIVE =====
    for colour_name, colour in [("White", (1.0, 0.95, 0.9, 1)),
                                 ("Blue", (0.1, 0.3, 1.0, 1)),
                                 ("Green", (0.1, 1.0, 0.2, 1)),
                                 ("Red", (1.0, 0.05, 0.05, 1)),
                                 ("Orange", (1.0, 0.5, 0.05, 1)),
                                 ("Cyan", (0.1, 0.8, 0.9, 1)),
                                 ("Purple", (0.5, 0.1, 1.0, 1)),
                                 ("Warm_White", (1.0, 0.85, 0.6, 1))]:
        _create_led(f"Emissive_LED_{colour_name}", colour,
                    f"LED {colour_name.replace('_', ' ').lower()} glow",
                    ['emissive', 'led', colour_name.lower()])

    _create_lcd_screen("Emissive_LCD_Screen", "LCD screen glow with pixel pattern",
                       ['emissive', 'lcd', 'screen'])
    _create_backlit_panel("Emissive_Backlit_Panel", "Backlit appliance panel",
                          ['emissive', 'backlit', 'panel'])

    # ===== SPEAKER GRILLS =====
    _create_speaker_grill("Metal_Speaker_Grill",
                          "Perforated metal speaker grill", ['metal', 'grill', 'perforated'])
    _create_hex_grill("Metal_Hex_Grill",
                      "Hexagonal mesh grill", ['metal', 'grill', 'hex'])

    count = len([m for m in bpy.data.materials if m.asset_data])
    print(f"Created {count} material assets")


# ---------------------------------------------------------------------------
# PROCEDURAL MATERIAL BUILDERS
# ---------------------------------------------------------------------------
def _create_scratched_plastic(name, base_color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    noise_fine = nodes.new('ShaderNodeTexNoise')
    noise_coarse = nodes.new('ShaderNodeTexNoise')
    mix_s = nodes.new('ShaderNodeMix'); mix_s.data_type = 'FLOAT'
    ramp = nodes.new('ShaderNodeValToRGB')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = base_color
    mapping.inputs['Scale'].default_value = (1.0, 15.0, 1.0)
    noise_fine.inputs['Scale'].default_value = 200.0
    noise_fine.inputs['Detail'].default_value = 15.0
    noise_fine.inputs['Distortion'].default_value = 0.5
    noise_coarse.inputs['Scale'].default_value = 50.0
    noise_coarse.inputs['Detail'].default_value = 8.0
    noise_coarse.inputs['Distortion'].default_value = 1.0
    mix_s.inputs['Factor'].default_value = 0.3
    ramp.color_ramp.elements[0].position = 0.4
    ramp.color_ramp.elements[0].color = (0.1, 0.1, 0.1, 1)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (0.6, 0.6, 0.6, 1)
    bump.inputs['Strength'].default_value = 0.1

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise_fine.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise_coarse.inputs['Vector'])
    links.new(noise_fine.outputs['Fac'], mix_s.inputs['A'])
    links.new(noise_coarse.outputs['Fac'], mix_s.inputs['B'])
    links.new(mix_s.outputs['Result'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
    links.new(mix_s.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'plastics_scratched', description, tags)


def _create_edm_plastic(name, voronoi_scale, noise_scale, roughness, bump_str,
                        description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    noise = nodes.new('ShaderNodeTexNoise')
    mix_e = nodes.new('ShaderNodeMix'); mix_e.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = (0.04, 0.04, 0.04, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    voronoi.inputs['Scale'].default_value = voronoi_scale
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    noise.inputs['Scale'].default_value = noise_scale
    noise.inputs['Detail'].default_value = 8.0
    mix_e.inputs['Factor'].default_value = 0.4
    bump.inputs['Strength'].default_value = bump_str

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], mix_e.inputs['A'])
    links.new(noise.outputs['Fac'], mix_e.inputs['B'])
    links.new(mix_e.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'plastics_edm', description, tags)


def _create_soft_touch(name, base_color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Roughness'].default_value = 0.65
    set_sheen(bsdf, 0.5, 0.0)
    noise.inputs['Scale'].default_value = 800.0
    noise.inputs['Detail'].default_value = 12.0
    bump.inputs['Strength'].default_value = 0.05

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'plastics_soft_touch', description, tags)


def _create_brushed_metal(name, base_color, description, tags):
    mat = new_material(name)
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

    bsdf.inputs['Base Color'].default_value = base_color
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
    mark_asset(mat, 'metals_brushed', description, tags)


def _create_silicone(name, base_color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Roughness'].default_value = 0.4
    set_subsurface(bsdf, 0.8, 0.05)
    noise.inputs['Scale'].default_value = 100.0
    bump.inputs['Strength'].default_value = 0.05

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'rubber', description, tags)


def _create_wood(name, color_dark, color_light, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    wave = nodes.new('ShaderNodeTexWave')
    bump = nodes.new('ShaderNodeBump')

    mapping.inputs['Scale'].default_value = (8.0, 1.0, 1.0)
    noise.inputs['Scale'].default_value = 12.0
    noise.inputs['Detail'].default_value = 5.0
    noise.inputs['Distortion'].default_value = 1.5
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = color_dark
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = color_light
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 2.0
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    bsdf.inputs['Roughness'].default_value = 0.35
    bump.inputs['Strength'].default_value = 0.2

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(mapping.outputs['Vector'], wave.inputs['Vector'])
    links.new(wave.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'wood', description, tags)


def _create_cork(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_n = nodes.new('ShaderNodeMix'); mix_n.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    voronoi.inputs['Scale'].default_value = 25.0
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    noise.inputs['Scale'].default_value = 60.0
    noise.inputs['Detail'].default_value = 8.0
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.35, 0.25, 0.12, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.55, 0.42, 0.25, 1)
    mix_n.inputs['Factor'].default_value = 0.5
    bsdf.inputs['Roughness'].default_value = 0.95
    bump.inputs['Strength'].default_value = 0.4

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], mix_n.inputs['A'])
    links.new(noise.outputs['Fac'], mix_n.inputs['B'])
    links.new(mix_n.outputs['Result'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(mix_n.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'wood', description, tags)


def _create_woven_fabric(name, col_dark, col_light, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    wave_a = nodes.new('ShaderNodeTexWave')
    wave_b = nodes.new('ShaderNodeTexWave')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_w = nodes.new('ShaderNodeMix'); mix_w.data_type = 'FLOAT'
    mix_c = nodes.new('ShaderNodeMix'); mix_c.data_type = 'RGBA'
    bump = nodes.new('ShaderNodeBump')

    mapping.inputs['Scale'].default_value = (15.0, 15.0, 15.0)
    wave_a.wave_type = 'BANDS'; wave_a.bands_direction = 'X'; wave_a.wave_profile = 'SIN'
    wave_a.inputs['Scale'].default_value = 20.0; wave_a.inputs['Distortion'].default_value = 0.5
    wave_b.wave_type = 'BANDS'; wave_b.bands_direction = 'Y'; wave_b.wave_profile = 'SIN'
    wave_b.inputs['Scale'].default_value = 20.0; wave_b.inputs['Distortion'].default_value = 0.5
    noise.inputs['Scale'].default_value = 50.0; noise.inputs['Detail'].default_value = 5.0
    ramp.color_ramp.elements[0].position = 0.4; ramp.color_ramp.elements[0].color = col_dark
    ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = col_light
    mix_w.inputs['Factor'].default_value = 0.5
    bsdf.inputs['Roughness'].default_value = 0.85
    set_sheen(bsdf, 0.3)
    bump.inputs['Strength'].default_value = 0.15

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_a.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_b.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    links.new(wave_a.outputs['Fac'], mix_w.inputs['A'])
    links.new(wave_b.outputs['Fac'], mix_w.inputs['B'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], mix_c.inputs['A'])
    links.new(ramp.outputs['Color'], mix_c.inputs['B'])
    links.new(mix_w.outputs['Result'], mix_c.inputs['Factor'])
    links.new(mix_c.outputs['Result'], bsdf.inputs['Base Color'])
    links.new(mix_w.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'fabric', description, tags)


def _create_canvas_fabric(name, col_dark, col_light, description, tags):
    # Simplified canvas — coarser weave than woven
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    bump = nodes.new('ShaderNodeBump')

    noise.inputs['Scale'].default_value = 40.0
    noise.inputs['Detail'].default_value = 8.0
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = col_dark
    ramp.color_ramp.elements[1].position = 0.65; ramp.color_ramp.elements[1].color = col_light
    bsdf.inputs['Roughness'].default_value = 0.95
    set_sheen(bsdf, 0.2)
    bump.inputs['Strength'].default_value = 0.25

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'fabric', description, tags)


def _create_felt(name, base_color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Roughness'].default_value = 1.0
    set_sheen(bsdf, 0.8)
    noise.inputs['Scale'].default_value = 300.0
    noise.inputs['Detail'].default_value = 10.0
    bump.inputs['Strength'].default_value = 0.08

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'fabric', description, tags)


def _create_mesh_fabric(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    ramp = nodes.new('ShaderNodeValToRGB')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1)
    bsdf.inputs['Roughness'].default_value = 0.9
    voronoi.inputs['Scale'].default_value = 80.0
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    ramp.color_ramp.elements[0].position = 0.1
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
    ramp.color_ramp.elements[1].position = 0.3
    ramp.color_ramp.elements[1].color = (0.12, 0.12, 0.12, 1)
    bump.inputs['Strength'].default_value = 0.15

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(voronoi.outputs['Distance'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'fabric', description, tags)


def _create_concrete(name, base_scale, detail_scale, roughness, bump_str, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise_b = nodes.new('ShaderNodeTexNoise')
    noise_d = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_n = nodes.new('ShaderNodeMix'); mix_n.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    noise_b.inputs['Scale'].default_value = base_scale
    noise_b.inputs['Detail'].default_value = 6.0
    noise_d.inputs['Scale'].default_value = detail_scale
    noise_d.inputs['Detail'].default_value = 12.0
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.35, 0.34, 0.32, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.50, 0.49, 0.46, 1)
    mix_n.inputs['Factor'].default_value = 0.3
    bsdf.inputs['Roughness'].default_value = roughness
    bump.inputs['Strength'].default_value = bump_str

    links.new(coord.outputs['Object'], noise_b.inputs['Vector'])
    links.new(coord.outputs['Object'], noise_d.inputs['Vector'])
    links.new(noise_b.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(noise_b.outputs['Fac'], mix_n.inputs['A'])
    links.new(noise_d.outputs['Fac'], mix_n.inputs['B'])
    links.new(mix_n.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'concrete_stone', description, tags)


def _create_marble(name, col_light, col_dark, description, tags):
    mat = new_material(name)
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
    ramp.color_ramp.elements[0].position = 0.4; ramp.color_ramp.elements[0].color = col_light
    ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = col_dark

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Color'], wave.inputs['Vector'])
    links.new(wave.outputs['Color'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'concrete_stone', description, tags)


def _create_terrazzo(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    bump = nodes.new('ShaderNodeBump')

    voronoi.inputs['Scale'].default_value = 8.0
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    noise.inputs['Scale'].default_value = 50.0
    noise.inputs['Detail'].default_value = 4.0
    ramp.color_ramp.elements[0].position = 0.1
    ramp.color_ramp.elements[0].color = (0.55, 0.53, 0.5, 1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (0.85, 0.83, 0.8, 1)
    bsdf.inputs['Roughness'].default_value = 0.1
    bump.inputs['Strength'].default_value = 0.05

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'concrete_stone', description, tags)


def _create_grip_textured(name, base_color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Roughness'].default_value = 0.8
    noise.inputs['Scale'].default_value = 1000.0
    noise.inputs['Detail'].default_value = 15.0
    bump.inputs['Strength'].default_value = 0.2

    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'grips', description, tags)


def _create_diamond_knurl(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    wave_a = nodes.new('ShaderNodeTexWave')
    wave_b = nodes.new('ShaderNodeTexWave')
    math_mul = nodes.new('ShaderNodeMath'); math_mul.operation = 'MULTIPLY'
    noise = nodes.new('ShaderNodeTexNoise')
    mix_f = nodes.new('ShaderNodeMix'); mix_f.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Base Color'].default_value = (0.03, 0.03, 0.03, 1)
    bsdf.inputs['Roughness'].default_value = 0.75
    mapping.inputs['Scale'].default_value = (20.0, 20.0, 20.0)
    wave_a.wave_type = 'BANDS'; wave_a.bands_direction = 'DIAGONAL'; wave_a.wave_profile = 'SIN'
    wave_a.inputs['Scale'].default_value = 8.0
    wave_b.wave_type = 'BANDS'; wave_b.bands_direction = 'DIAGONAL'; wave_b.wave_profile = 'SIN'
    wave_b.inputs['Scale'].default_value = 8.0
    noise.inputs['Scale'].default_value = 500.0; noise.inputs['Detail'].default_value = 10.0
    mix_f.inputs['Factor'].default_value = 0.15
    bump.inputs['Strength'].default_value = 0.4

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_a.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_b.inputs['Vector'])
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    links.new(wave_a.outputs['Fac'], math_mul.inputs[0])
    links.new(wave_b.outputs['Fac'], math_mul.inputs[1])
    links.new(math_mul.outputs['Value'], mix_f.inputs['A'])
    links.new(noise.outputs['Fac'], mix_f.inputs['B'])
    links.new(mix_f.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'grips', description, tags)


def _create_carbon_fibre(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    wave_a = nodes.new('ShaderNodeTexWave')
    wave_b = nodes.new('ShaderNodeTexWave')
    mix_w = nodes.new('ShaderNodeMix'); mix_w.data_type = 'FLOAT'
    ramp = nodes.new('ShaderNodeValToRGB')
    bump = nodes.new('ShaderNodeBump')

    bsdf.inputs['Metallic'].default_value = 0.1
    bsdf.inputs['Roughness'].default_value = 0.15
    mapping.inputs['Scale'].default_value = (10.0, 10.0, 10.0)
    wave_a.wave_type = 'BANDS'; wave_a.bands_direction = 'DIAGONAL'; wave_a.wave_profile = 'SIN'
    wave_a.inputs['Scale'].default_value = 12.0; wave_a.inputs['Distortion'].default_value = 0.3
    wave_b.wave_type = 'BANDS'; wave_b.bands_direction = 'DIAGONAL'; wave_b.wave_profile = 'SIN'
    wave_b.inputs['Scale'].default_value = 12.0; wave_b.inputs['Distortion'].default_value = 0.3
    mix_w.inputs['Factor'].default_value = 0.5
    ramp.color_ramp.elements[0].position = 0.4
    ramp.color_ramp.elements[0].color = (0.01, 0.01, 0.01, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.06, 0.06, 0.06, 1)
    bump.inputs['Strength'].default_value = 0.15

    links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_a.inputs['Vector'])
    links.new(mapping.outputs['Vector'], wave_b.inputs['Vector'])
    links.new(wave_a.outputs['Fac'], mix_w.inputs['A'])
    links.new(wave_b.outputs['Fac'], mix_w.inputs['B'])
    links.new(mix_w.outputs['Result'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(mix_w.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'grips', description, tags)


def _create_carbon_fibre_matte(name, description, tags):
    # Same structure as glossy but higher roughness
    _create_carbon_fibre(name, description, tags)
    mat = bpy.data.materials[name]
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Roughness'].default_value = 0.45


def _create_leather(name, base_color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')
    mix_n = nodes.new('ShaderNodeMix'); mix_n.data_type = 'FLOAT'
    bump = nodes.new('ShaderNodeBump')

    voronoi.inputs['Scale'].default_value = 20.0
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    noise.inputs['Scale'].default_value = 80.0
    noise.inputs['Detail'].default_value = 10.0
    r, g, b, a = base_color
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (r * 0.7, g * 0.7, b * 0.7, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (r * 1.2, g * 1.2, b * 1.2, 1)
    mix_n.inputs['Factor'].default_value = 0.4
    bsdf.inputs['Roughness'].default_value = 0.6
    set_sheen(bsdf, 0.15)
    bump.inputs['Strength'].default_value = 0.3

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], mix_n.inputs['A'])
    links.new(noise.outputs['Fac'], mix_n.inputs['B'])
    links.new(mix_n.outputs['Result'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(mix_n.outputs['Result'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    mark_asset(mat, 'grips', description, tags)


def _create_led(name, color, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    emit = nodes.new('ShaderNodeEmission')
    emit.inputs['Color'].default_value = color
    emit.inputs['Strength'].default_value = 5.0
    links.new(emit.outputs['Emission'], out.inputs['Surface'])
    mark_asset(mat, 'emissive', description, tags)


def _create_lcd_screen(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    emit = nodes.new('ShaderNodeEmission')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    mix_s = nodes.new('ShaderNodeMixShader')
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    ramp = nodes.new('ShaderNodeValToRGB')

    emit.inputs['Color'].default_value = (0.6, 0.75, 1.0, 1)
    emit.inputs['Strength'].default_value = 3.0
    bsdf.inputs['Base Color'].default_value = (0.01, 0.01, 0.01, 1)
    bsdf.inputs['Roughness'].default_value = 0.1
    noise.inputs['Scale'].default_value = 200.0
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.8, 0.8, 0.8, 1)
    ramp.color_ramp.elements[1].position = 0.5; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)

    links.new(coord.outputs['UV'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], mix_s.inputs['Fac'])
    links.new(bsdf.outputs['BSDF'], mix_s.inputs[1])
    links.new(emit.outputs['Emission'], mix_s.inputs[2])
    links.new(mix_s.outputs['Shader'], out.inputs['Surface'])
    mark_asset(mat, 'emissive', description, tags)


def _create_backlit_panel(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    emit = nodes.new('ShaderNodeEmission')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    mix_s = nodes.new('ShaderNodeMixShader')

    emit.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1)
    emit.inputs['Strength'].default_value = 2.0
    bsdf.inputs['Base Color'].default_value = (0.85, 0.85, 0.85, 1)
    bsdf.inputs['Roughness'].default_value = 0.5
    set_transmission(bsdf, 0.6)
    mix_s.inputs['Fac'].default_value = 0.7

    links.new(bsdf.outputs['BSDF'], mix_s.inputs[1])
    links.new(emit.outputs['Emission'], mix_s.inputs[2])
    links.new(mix_s.outputs['Shader'], out.inputs['Surface'])
    mark_asset(mat, 'emissive', description, tags)


def _create_speaker_grill(name, description, tags):
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    ramp = nodes.new('ShaderNodeValToRGB')

    bsdf.inputs['Base Color'].default_value = (0.15, 0.15, 0.15, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.35
    voronoi.inputs['Scale'].default_value = 40.0
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 0.0)
    ramp.color_ramp.elements[1].position = 0.15; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if hasattr(mat, 'blend_method'):
        mat.blend_method = 'CLIP'
    if hasattr(mat, 'shadow_method'):
        mat.shadow_method = 'CLIP'
    mark_asset(mat, 'grips', description, tags)


def _create_hex_grill(name, description, tags):
    # Uses voronoi with slightly different settings for hex feel
    mat = new_material(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    coord = nodes.new('ShaderNodeTexCoord')
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    ramp = nodes.new('ShaderNodeValToRGB')

    bsdf.inputs['Base Color'].default_value = (0.18, 0.18, 0.18, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.3
    voronoi.inputs['Scale'].default_value = 30.0
    if hasattr(voronoi, 'voronoi_dimensions'):
        voronoi.voronoi_dimensions = '3D'
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 0.0)
    ramp.color_ramp.elements[1].position = 0.12; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    links.new(coord.outputs['Object'], voronoi.inputs['Vector'])
    links.new(voronoi.outputs['Distance'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if hasattr(mat, 'blend_method'):
        mat.blend_method = 'CLIP'
    if hasattr(mat, 'shadow_method'):
        mat.shadow_method = 'CLIP'
    mark_asset(mat, 'grips', description, tags)


# ---------------------------------------------------------------------------
# 3D PROPS
# ---------------------------------------------------------------------------
def create_all_props():
    """Create basic 3D props for product visualisation."""
    print("Creating props...")

    # Move everything to a props collection
    props_coll = bpy.data.collections.new("Blenderite_Props")
    bpy.context.scene.collection.children.link(props_coll)

    _create_usb_c_port(props_coll)
    _create_push_button(props_coll)
    _create_toggle_switch(props_coll)
    _create_rotary_knob(props_coll)
    _create_hex_screw(props_coll, "Screw_M3_Hex", 0.003, 0.002,
                      "M3 hex socket cap screw", ['fastener', 'screw', 'hex', 'm3'])
    _create_hex_screw(props_coll, "Screw_M4_Hex", 0.004, 0.003,
                      "M4 hex socket cap screw", ['fastener', 'screw', 'hex', 'm4'])
    _create_phillips_screw(props_coll)
    _create_reference_hand(props_coll)
    _create_phone_shape(props_coll)
    _create_pen(props_coll)
    _create_coffee_cup(props_coll)
    _create_desk_surface(props_coll)

    count = len([o for o in bpy.data.objects if o.asset_data])
    print(f"Created {count} prop assets")


def _add_to_collection(obj, collection):
    """Move an object into the specified collection."""
    for c in obj.users_collection:
        c.objects.unlink(obj)
    collection.objects.link(obj)


def _create_usb_c_port(coll):
    """USB-C port — rounded rectangle cutout shape."""
    bm = bmesh.new()
    # Approximate USB-C shape: rounded rectangle 8.25mm x 2.4mm
    w, h, d = 0.008, 0.0024, 0.007
    r = h / 2
    verts = []
    seg = 8
    # Left semicircle
    for i in range(seg + 1):
        angle = math.pi / 2 + math.pi * i / seg
        verts.append(bm.verts.new((-w / 2 + r + r * math.cos(angle), r * math.sin(angle), 0)))
    # Right semicircle
    for i in range(seg + 1):
        angle = -math.pi / 2 + math.pi * i / seg
        verts.append(bm.verts.new((w / 2 - r + r * math.cos(angle), r * math.sin(angle), 0)))

    # Create face from verts
    bm.faces.new(verts)
    # Extrude for depth
    result = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, 0, -d),
                        verts=[v for v in result['geom'] if isinstance(v, bmesh.types.BMVert)])

    mesh = bpy.data.meshes.new("USB_C_Port")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("USB_C_Port", mesh)
    bpy.context.collection.objects.link(obj)
    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_electronics', "USB-C port shape (8.25mm x 2.4mm)",
               ['prop', 'usb-c', 'port', 'electronics'])


def _create_push_button(coll):
    """Small tactile push button."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.004, depth=0.003, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Button_Push_Round"
    # Slight dome on top
    bpy.ops.object.shade_smooth()
    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_controls', "Round push button (8mm diameter)",
               ['prop', 'button', 'push', 'control'])


def _create_toggle_switch(coll):
    """Simple toggle switch lever."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.002, depth=0.008, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Switch_Toggle"
    obj.rotation_euler[0] = math.radians(30)
    bpy.ops.object.shade_smooth()
    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_controls', "Toggle switch lever",
               ['prop', 'switch', 'toggle', 'control'])


def _create_rotary_knob(coll):
    """Rotary knob / dial."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.006, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Knob_Rotary"
    bpy.ops.object.shade_smooth()
    # Add grip ring via modifier
    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_controls', "Rotary knob / dial (16mm diameter)",
               ['prop', 'knob', 'rotary', 'dial', 'control'])


def _create_hex_screw(coll, name, radius, head_height, description, tags):
    """Hex socket cap screw."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=6, radius=radius, depth=head_height, location=(0, 0, 0))
    head = bpy.context.active_object
    head.name = name

    # Add shaft
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius * 0.6, depth=radius * 4, location=(0, 0, -head_height / 2 - radius * 2))
    shaft = bpy.context.active_object

    # Join
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()

    _add_to_collection(head, coll)
    mark_asset(head, 'props_fasteners', description, tags)


def _create_phillips_screw(coll):
    """Phillips head screw."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.003, depth=0.002, location=(0, 0, 0))
    head = bpy.context.active_object
    head.name = "Screw_Phillips"

    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.0015, depth=0.008, location=(0, 0, -0.005))
    shaft = bpy.context.active_object

    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    bpy.ops.object.shade_smooth()

    _add_to_collection(head, coll)
    mark_asset(head, 'props_fasteners', "Phillips head screw",
               ['prop', 'screw', 'phillips', 'fastener'])


def _create_reference_hand(coll):
    """Simplified hand outline for scale reference — flat palm shape."""
    bm = bmesh.new()
    # Simple hand outline as a flat mesh (palm + fingers)
    palm_verts = [
        (-0.04, 0, 0), (-0.04, 0.08, 0), (-0.02, 0.09, 0),
        (0.0, 0.15, 0),  # index
        (0.005, 0.09, 0), (0.01, 0.155, 0),  # middle
        (0.02, 0.09, 0), (0.025, 0.145, 0),  # ring
        (0.035, 0.085, 0), (0.04, 0.13, 0),  # pinky
        (0.04, 0.08, 0), (0.04, 0, 0),
    ]
    verts = [bm.verts.new(v) for v in palm_verts]
    bm.faces.new(verts)
    # Extrude thin for slight thickness
    result = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, 0, 0.01),
                        verts=[v for v in result['geom'] if isinstance(v, bmesh.types.BMVert)])

    mesh = bpy.data.meshes.new("Reference_Hand")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Reference_Hand", mesh)
    bpy.context.collection.objects.link(obj)
    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_human', "Simplified hand for scale reference",
               ['prop', 'hand', 'reference', 'human', 'scale'])


def _create_phone_shape(coll):
    """Generic smartphone shape for context."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Phone_Generic"
    obj.scale = (0.035, 0.075, 0.004)
    bpy.ops.object.transform_apply(scale=True)

    # Add bevel modifier for rounded edges
    bevel = obj.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.002
    bevel.segments = 4
    bpy.ops.object.shade_smooth()

    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_context', "Generic smartphone shape (70mm x 150mm x 8mm)",
               ['prop', 'phone', 'smartphone', 'context'])


def _create_pen(coll):
    """Simple pen / stylus shape."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.004, depth=0.14, location=(0, 0, 0))
    body = bpy.context.active_object
    body.name = "Pen_Simple"

    # Tapered tip
    bpy.ops.mesh.primitive_cone_add(radius1=0.004, radius2=0.001, depth=0.015,
                                     location=(0, 0, -0.0775))
    tip = bpy.context.active_object
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    bpy.ops.object.shade_smooth()

    _add_to_collection(body, coll)
    mark_asset(body, 'props_context', "Simple pen / stylus (140mm length)",
               ['prop', 'pen', 'stylus', 'context'])


def _create_coffee_cup(coll):
    """Coffee cup via lathe / spin."""
    bm = bmesh.new()
    # Profile points for half-cup cross-section (in XZ plane)
    profile = [
        (0.035, 0, 0.0),    # base outer edge
        (0.038, 0, 0.005),   # base-to-wall transition
        (0.04, 0, 0.07),    # wall top outer
        (0.037, 0, 0.07),   # rim inner
        (0.035, 0, 0.065),  # wall top inner
        (0.035, 0, 0.005),  # wall bottom inner
        (0.0, 0, 0.0),      # base centre
    ]
    verts = [bm.verts.new(p) for p in profile]
    for i in range(len(verts) - 1):
        bm.edges.new([verts[i], verts[i + 1]])

    # Spin to create cup
    bmesh.ops.spin(bm, geom=bm.edges[:] + bm.verts[:],
                   cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=32)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0001)

    mesh = bpy.data.meshes.new("Coffee_Cup")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Coffee_Cup", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()

    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_context', "Coffee cup (80mm diameter, 70mm tall)",
               ['prop', 'cup', 'coffee', 'mug', 'context'])


def _create_desk_surface(coll):
    """Large desk/table surface for context layouts."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.01))
    obj = bpy.context.active_object
    obj.name = "Desk_Surface"
    obj.scale = (0.6, 0.4, 0.01)
    bpy.ops.object.transform_apply(scale=True)

    _add_to_collection(obj, coll)
    mark_asset(obj, 'props_context', "Desk surface (1200mm x 800mm)",
               ['prop', 'desk', 'table', 'surface', 'context'])


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    print("\n=== Blenderite Asset Library Generator ===\n")

    # Clean the scene
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Create all materials
    try:
        create_all_materials()
    except Exception as e:
        print(f"Error creating materials: {e}")

    # Create all props
    try:
        create_all_props()
    except Exception as e:
        print(f"Error creating props: {e}")

    # Save the file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "blenderite_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output_path, check_existing=False)

    mat_count = len([m for m in bpy.data.materials if m.asset_data])
    obj_count = len([o for o in bpy.data.objects if o.asset_data])
    print(f"\n=== Done! ===")
    print(f"Materials: {mat_count}")
    print(f"Props: {obj_count}")
    print(f"Saved to: {output_path}")
    print(f"\nTo use: Edit > Preferences > File Paths > Asset Libraries")
    print(f"Add the folder: {script_dir}")


if __name__ == "__main__":
    main()
