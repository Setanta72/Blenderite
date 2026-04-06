# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender

"""
Operators module - Blender operators for the Blenderite addon.
"""

import bpy
import math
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


def _setup_hdri_world(filepath):
    """Set up the World shader nodes for HDRI environment lighting.

    Node graph (when background visible):
        TexCoord → Mapping → EnvTex → BG_Lighting ─┐
                                                     ├─ MixShader → Output
        LightPath (Is Camera Ray) ──────────────────┘
                              BG_Camera (solid colour) ─┘

    When HDRI background is hidden, the MixShader uses Is Camera Ray
    to swap in BG_Camera (a plain colour) for what the camera sees,
    while reflections/lighting still come from BG_Lighting (the HDRI).
    """
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True

    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    # --- Output ---
    out = nodes.new('ShaderNodeOutputWorld')
    out.location = (600, 0)

    # --- Mix Shader: blends HDRI vs solid background per ray type ---
    mix_shader = nodes.new('ShaderNodeMixShader')
    mix_shader.location = (400, 0)
    mix_shader.name = 'BLENDERITE_HDRI_MixShader'

    # --- Light Path node ---
    light_path = nodes.new('ShaderNodeLightPath')
    light_path.location = (200, 200)

    # --- BG_Lighting: the HDRI environment (used for everything) ---
    bg_light = nodes.new('ShaderNodeBackground')
    bg_light.location = (200, 0)
    bg_light.name = 'BLENDERITE_BG_Lighting'

    # --- BG_Camera: solid colour shown to camera when HDRI bg is hidden ---
    bg_camera = nodes.new('ShaderNodeBackground')
    bg_camera.location = (200, -200)
    bg_camera.name = 'BLENDERITE_BG_Camera'
    bg_camera.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1)
    bg_camera.inputs['Strength'].default_value = 1.0

    # --- Environment Texture ---
    env_tex = nodes.new('ShaderNodeTexEnvironment')
    env_tex.location = (-200, 0)

    # --- Mapping (for rotation) ---
    mapping = nodes.new('ShaderNodeMapping')
    mapping.location = (-500, 0)
    mapping.name = 'BLENDERITE_HDRI_Mapping'

    # --- Texture Coordinate ---
    coord = nodes.new('ShaderNodeTexCoord')
    coord.location = (-700, 0)

    # Load the HDRI image
    img = bpy.data.images.load(filepath, check_existing=True)
    env_tex.image = img

    # --- Wire up ---
    links.new(coord.outputs['Generated'], mapping.inputs['Vector'])
    links.new(mapping.outputs['Vector'], env_tex.inputs['Vector'])
    links.new(env_tex.outputs['Color'], bg_light.inputs['Color'])

    # MixShader: Fac=0 → input 1 (HDRI), Fac=1 → input 2 (solid)
    # When bg visible: Fac is forced to 0 (no mixing, HDRI everywhere)
    # When bg hidden:  Fac = Is Camera Ray (camera sees solid, rest sees HDRI)
    links.new(bg_light.outputs['Background'], mix_shader.inputs[1])
    links.new(bg_camera.outputs['Background'], mix_shader.inputs[2])
    links.new(mix_shader.outputs['Shader'], out.inputs['Surface'])

    # Default: HDRI background visible (Fac = 0, no camera separation)
    mix_shader.inputs['Fac'].default_value = 0.0
    # The Light Path link is NOT connected by default — we connect/disconnect
    # it via the toggle operator

    return mapping


def _get_hdri_mapping():
    """Find the HDRI Mapping node in the current World shader."""
    world = bpy.context.scene.world
    if world and world.use_nodes:
        return world.node_tree.nodes.get('BLENDERITE_HDRI_Mapping')
    return None


class BLENDERITE_OT_load_hdri(bpy.types.Operator):
    """Load an HDRI environment map for lighting and reflections"""
    bl_idname = "blenderite.load_hdri"
    bl_label = "Load HDRI"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: bpy.props.StringProperty(
        subtype='FILE_PATH',
    )
    filter_glob: bpy.props.StringProperty(
        default="*.hdr;*.exr;*.png;*.jpg;*.jpeg",
        options={'HIDDEN'},
    )

    def execute(self, context):
        try:
            if not self.filepath:
                self.report({'WARNING'}, "No file selected")
                return {'CANCELLED'}

            mapping = _setup_hdri_world(self.filepath)

            # Reset rotation to 0
            context.scene.blenderite_hdri_rotation = 0.0

            # Make sure the viewport shows the HDRI
            for area in context.screen.areas:
                if area.type == 'VIEW_3D':
                    for space in area.spaces:
                        if space.type == 'VIEW_3D':
                            space.shading.use_scene_world = True

            import os
            name = os.path.basename(self.filepath)
            self.report({'INFO'}, f"HDRI loaded: {name}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"HDRI load failed: {e}")
            return {'CANCELLED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class BLENDERITE_OT_rotate_hdri(bpy.types.Operator):
    """Rotate the HDRI environment by a fixed step"""
    bl_idname = "blenderite.rotate_hdri"
    bl_label = "Rotate HDRI"
    bl_options = {'REGISTER', 'UNDO'}

    angle: bpy.props.FloatProperty(
        name="Angle",
        description="Rotation step in degrees",
        default=15.0,
    )

    def execute(self, context):
        mapping = _get_hdri_mapping()
        if not mapping:
            self.report({'WARNING'}, "No HDRI loaded — load one first")
            return {'CANCELLED'}

        # Update the scene property
        current = context.scene.blenderite_hdri_rotation
        new_angle = (current + self.angle) % 360.0
        context.scene.blenderite_hdri_rotation = new_angle

        # Apply to the Mapping node Z rotation
        mapping.inputs['Rotation'].default_value[2] = math.radians(new_angle)

        self.report({'INFO'}, f"HDRI rotation: {new_angle:.0f}°")
        return {'FINISHED'}


class BLENDERITE_OT_reset_hdri_rotation(bpy.types.Operator):
    """Reset HDRI rotation to 0 degrees"""
    bl_idname = "blenderite.reset_hdri_rotation"
    bl_label = "Reset HDRI Rotation"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        mapping = _get_hdri_mapping()
        if not mapping:
            self.report({'WARNING'}, "No HDRI loaded")
            return {'CANCELLED'}

        context.scene.blenderite_hdri_rotation = 0.0
        mapping.inputs['Rotation'].default_value[2] = 0.0

        self.report({'INFO'}, "HDRI rotation reset")
        return {'FINISHED'}


class BLENDERITE_OT_set_hdri_strength(bpy.types.Operator):
    """Adjust HDRI background brightness"""
    bl_idname = "blenderite.set_hdri_strength"
    bl_label = "Set HDRI Strength"
    bl_options = {'REGISTER', 'UNDO'}

    strength: bpy.props.FloatProperty(
        name="Strength",
        description="Background light strength",
        default=1.0,
        min=0.0,
        max=10.0,
    )

    def execute(self, context):
        world = context.scene.world
        if not world or not world.use_nodes:
            self.report({'WARNING'}, "No HDRI loaded")
            return {'CANCELLED'}

        # Target the lighting background node specifically
        bg = world.node_tree.nodes.get('BLENDERITE_BG_Lighting')
        if not bg:
            # Fallback for older setups
            for node in world.node_tree.nodes:
                if node.type == 'BACKGROUND':
                    bg = node
                    break

        if bg:
            bg.inputs['Strength'].default_value = self.strength
            context.scene.blenderite_hdri_strength = self.strength
            self.report({'INFO'}, f"HDRI strength: {self.strength:.1f}")
        return {'FINISHED'}


class BLENDERITE_OT_remove_hdri(bpy.types.Operator):
    """Remove HDRI and return to plain background"""
    bl_idname = "blenderite.remove_hdri"
    bl_label = "Remove HDRI"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        world = context.scene.world
        if world and world.use_nodes:
            nodes = world.node_tree.nodes
            links = world.node_tree.links
            nodes.clear()
            links.clear()

            # Restore simple background
            out = nodes.new('ShaderNodeOutputWorld')
            bg = nodes.new('ShaderNodeBackground')
            bg.inputs['Color'].default_value = (0.8, 0.8, 0.8, 1)
            world.node_tree.links.new(bg.outputs['Background'], out.inputs['Surface'])

        context.scene.blenderite_hdri_rotation = 0.0
        context.scene.blenderite_hdri_strength = 1.0

        self.report({'INFO'}, "HDRI removed")
        return {'FINISHED'}


class BLENDERITE_OT_toggle_hdri_background(bpy.types.Operator):
    """Toggle HDRI visibility as background (keeps lighting/reflections)"""
    bl_idname = "blenderite.toggle_hdri_background"
    bl_label = "Toggle HDRI Background"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        world = context.scene.world
        if not world or not world.use_nodes:
            self.report({'WARNING'}, "No HDRI loaded")
            return {'CANCELLED'}

        nodes = world.node_tree.nodes
        links = world.node_tree.links

        mix_shader = nodes.get('BLENDERITE_HDRI_MixShader')
        if not mix_shader:
            self.report({'WARNING'}, "HDRI not set up — reload it")
            return {'CANCELLED'}

        # Check current state: is Is Camera Ray connected to MixShader Fac?
        light_path = None
        for node in nodes:
            if node.type == 'LIGHT_PATH':
                light_path = node
                break

        if not light_path:
            self.report({'WARNING'}, "HDRI not set up correctly")
            return {'CANCELLED'}

        # Check if Is Camera Ray is connected to MixShader Fac
        is_connected = False
        for link in links:
            if (link.from_node == light_path and
                    link.from_socket == light_path.outputs['Is Camera Ray'] and
                    link.to_node == mix_shader and
                    link.to_socket == mix_shader.inputs['Fac']):
                is_connected = True
                break

        if is_connected:
            # Currently hidden → make visible: disconnect Light Path, set Fac to 0
            for link in links:
                if (link.from_node == light_path and
                        link.to_node == mix_shader and
                        link.to_socket == mix_shader.inputs['Fac']):
                    links.remove(link)
                    break
            mix_shader.inputs['Fac'].default_value = 0.0
            context.scene.blenderite_hdri_bg_visible = True
            self.report({'INFO'}, "HDRI background: visible")
        else:
            # Currently visible → hide: connect Is Camera Ray to Fac
            links.new(light_path.outputs['Is Camera Ray'], mix_shader.inputs['Fac'])
            context.scene.blenderite_hdri_bg_visible = False
            self.report({'INFO'}, "HDRI background: hidden (lighting preserved)")

        return {'FINISHED'}


# ---------------------------------------------------------------------------
# ASSET LIBRARY MANAGEMENT
# ---------------------------------------------------------------------------

def _get_addon_assets_dir():
    """Get the assets directory bundled with the addon."""
    import pathlib
    addon_dir = pathlib.Path(__file__).parent.parent
    return str(addon_dir / "assets")


class BLENDERITE_OT_register_asset_library(bpy.types.Operator):
    """Register the Blenderite asset library in Blender's preferences"""
    bl_idname = "blenderite.register_asset_library"
    bl_label = "Register Asset Library"
    bl_options = {'REGISTER'}

    directory: bpy.props.StringProperty(
        subtype='DIR_PATH',
        description="Folder containing .blend asset files and blender_assets.cats.txt"
    )

    def execute(self, context):
        try:
            target_dir = self.directory if self.directory else _get_addon_assets_dir()

            # Check if already registered
            prefs = context.preferences
            asset_libs = prefs.filepaths.asset_libraries
            for lib in asset_libs:
                if lib.name == "Blenderite":
                    lib.path = target_dir
                    self.report({'INFO'}, f"Updated Blenderite library path: {target_dir}")
                    return {'FINISHED'}

            # Register new
            bpy.ops.preferences.asset_library_add(directory=target_dir)
            # Rename to Blenderite
            new_lib = asset_libs[-1]
            new_lib.name = "Blenderite"

            self.report({'INFO'}, f"Blenderite asset library registered: {target_dir}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Failed to register library: {e}")
            return {'CANCELLED'}

    def invoke(self, context, event):
        # If bundled assets exist, use them directly
        bundled = _get_addon_assets_dir()
        if os.path.isfile(os.path.join(bundled, "blender_assets.cats.txt")):
            self.directory = bundled
            return self.execute(context)
        # Otherwise open folder picker
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class BLENDERITE_OT_register_custom_library(bpy.types.Operator):
    """Register a custom asset library folder"""
    bl_idname = "blenderite.register_custom_library"
    bl_label = "Add Custom Library..."
    bl_options = {'REGISTER'}

    directory: bpy.props.StringProperty(subtype='DIR_PATH')

    def execute(self, context):
        if not self.directory:
            self.report({'WARNING'}, "No folder selected")
            return {'CANCELLED'}
        try:
            bpy.ops.preferences.asset_library_add(directory=self.directory)
            self.report({'INFO'}, f"Asset library added: {self.directory}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Failed: {e}")
            return {'CANCELLED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


# ---------------------------------------------------------------------------
# PBR TEXTURE IMPORTER
# ---------------------------------------------------------------------------

# Common PBR map suffixes
_PBR_MAP_SUFFIXES = {
    'base_color': ['_basecolor', '_diffuse', '_albedo', '_color', '_col', '_diff', '_base_color'],
    'roughness': ['_roughness', '_rough', '_rgh'],
    'metallic': ['_metallic', '_metal', '_met', '_metalness'],
    'normal': ['_normal', '_nor', '_nrm', '_norm', '_normal_gl', '_normal_ogl'],
    'height': ['_height', '_displacement', '_disp', '_bump', '_hgt'],
    'ao': ['_ao', '_ambient_occlusion', '_ambientocclusion', '_occlusion'],
}


def _detect_map_type(filename):
    """Detect PBR map type from filename."""
    name_lower = os.path.splitext(filename)[0].lower()
    for map_type, suffixes in _PBR_MAP_SUFFIXES.items():
        for suffix in suffixes:
            if name_lower.endswith(suffix):
                return map_type, name_lower[:-len(suffix)]
    return None, name_lower


def _group_texture_sets(folder):
    """Scan a folder and group textures into PBR sets by common prefix."""
    image_exts = {'.png', '.jpg', '.jpeg', '.tif', '.tiff', '.exr', '.hdr', '.bmp'}
    sets = {}
    singles = []

    for f in os.listdir(folder):
        ext = os.path.splitext(f)[1].lower()
        if ext not in image_exts:
            continue

        map_type, prefix = _detect_map_type(f)
        if map_type:
            if prefix not in sets:
                sets[prefix] = {}
            sets[prefix][map_type] = os.path.join(folder, f)
        else:
            singles.append(os.path.join(folder, f))

    return sets, singles


class BLENDERITE_OT_import_pbr_textures(bpy.types.Operator):
    """Import a folder of PBR texture maps as materials"""
    bl_idname = "blenderite.import_pbr_textures"
    bl_label = "Import PBR Textures"
    bl_options = {'REGISTER', 'UNDO'}

    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    filter_glob: bpy.props.StringProperty(
        default="*", options={'HIDDEN'})

    def execute(self, context):
        if not self.directory:
            self.report({'WARNING'}, "No folder selected")
            return {'CANCELLED'}

        try:
            sets, singles = _group_texture_sets(self.directory)
            created = 0

            # Create materials from PBR sets
            for prefix, maps in sets.items():
                mat_name = f"PBR_{prefix.replace('-', '_').replace(' ', '_').title()}"
                try:
                    self._create_pbr_material(mat_name, maps)
                    created += 1
                except Exception as e:
                    log(f"PBR import error for {prefix}: {e}")

            # Create simple diffuse materials from orphan images
            for filepath in singles:
                base = os.path.splitext(os.path.basename(filepath))[0]
                mat_name = f"Photo_{base.replace('-', '_').replace(' ', '_').title()}"
                try:
                    self._create_photo_material(mat_name, filepath)
                    created += 1
                except Exception as e:
                    log(f"Photo import error for {base}: {e}")

            self.report({'INFO'}, f"Imported {created} PBR materials from {self.directory}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"PBR import failed: {e}")
            return {'CANCELLED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

    def _create_pbr_material(self, name, maps):
        """Build a Principled BSDF material from a dict of PBR map filepaths."""
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links

        bsdf = nodes.get("Principled BSDF")
        out = nodes.get("Material Output")

        coord = nodes.new('ShaderNodeTexCoord')
        coord.location = (-800, 0)
        mapping = nodes.new('ShaderNodeMapping')
        mapping.location = (-600, 0)
        links.new(coord.outputs['UV'], mapping.inputs['Vector'])

        y_offset = 300
        for map_type, filepath in maps.items():
            img = bpy.data.images.load(filepath, check_existing=True)
            tex = nodes.new('ShaderNodeTexImage')
            tex.image = img
            tex.location = (-300, y_offset)
            links.new(mapping.outputs['Vector'], tex.inputs['Vector'])

            if map_type == 'base_color':
                links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
            elif map_type == 'roughness':
                img.colorspace_settings.name = 'Non-Color'
                links.new(tex.outputs['Color'], bsdf.inputs['Roughness'])
            elif map_type == 'metallic':
                img.colorspace_settings.name = 'Non-Color'
                links.new(tex.outputs['Color'], bsdf.inputs['Metallic'])
            elif map_type == 'normal':
                img.colorspace_settings.name = 'Non-Color'
                normal_map = nodes.new('ShaderNodeNormalMap')
                normal_map.location = (-100, y_offset)
                links.new(tex.outputs['Color'], normal_map.inputs['Color'])
                links.new(normal_map.outputs['Normal'], bsdf.inputs['Normal'])
            elif map_type == 'height':
                img.colorspace_settings.name = 'Non-Color'
                bump = nodes.new('ShaderNodeBump')
                bump.inputs['Strength'].default_value = 0.3
                bump.location = (-100, y_offset)
                links.new(tex.outputs['Color'], bump.inputs['Height'])
                # Only connect if no normal map already connected
                if not bsdf.inputs['Normal'].links:
                    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

            y_offset -= 300

        mark_asset(mat, 'pbr_photo', f"PBR material from {name}", ['pbr', 'imported'])

    def _create_photo_material(self, name, filepath):
        """Create a simple material from a single photo (diffuse only)."""
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links

        bsdf = nodes.get("Principled BSDF")
        coord = nodes.new('ShaderNodeTexCoord')
        coord.location = (-600, 0)
        mapping = nodes.new('ShaderNodeMapping')
        mapping.location = (-400, 0)
        tex = nodes.new('ShaderNodeTexImage')
        tex.location = (-200, 0)

        img = bpy.data.images.load(filepath, check_existing=True)
        tex.image = img

        links.new(coord.outputs['UV'], mapping.inputs['Vector'])
        links.new(mapping.outputs['Vector'], tex.inputs['Vector'])
        links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])

        bsdf.inputs['Roughness'].default_value = 0.5
        mark_asset(mat, 'pbr_photo', f"Photo material from {os.path.basename(filepath)}",
                   ['photo', 'imported'])


# ---------------------------------------------------------------------------
# 3D PROP IMPORTER
# ---------------------------------------------------------------------------

class BLENDERITE_OT_import_prop(bpy.types.Operator):
    """Import 3D model files as prop assets"""
    bl_idname = "blenderite.import_prop"
    bl_label = "Import 3D Props"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: bpy.props.StringProperty(subtype='FILE_PATH')
    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    files: bpy.props.CollectionProperty(type=bpy.types.OperatorFileListElement)

    filter_glob: bpy.props.StringProperty(
        default="*.fbx;*.obj;*.glb;*.gltf;*.stl;*.ply;*.blend",
        options={'HIDDEN'},
    )

    def execute(self, context):
        if not self.directory:
            self.report({'WARNING'}, "No files selected")
            return {'CANCELLED'}

        imported = 0
        for f in self.files:
            filepath = os.path.join(self.directory, f.name)
            ext = os.path.splitext(f.name)[1].lower()
            try:
                before = set(bpy.data.objects.keys())

                if ext == '.fbx':
                    bpy.ops.import_scene.fbx(filepath=filepath)
                elif ext == '.obj':
                    bpy.ops.wm.obj_import(filepath=filepath)
                elif ext in ('.glb', '.gltf'):
                    bpy.ops.import_scene.gltf(filepath=filepath)
                elif ext == '.stl':
                    bpy.ops.import_mesh.stl(filepath=filepath)
                elif ext == '.ply':
                    bpy.ops.import_mesh.ply(filepath=filepath)
                else:
                    continue

                after = set(bpy.data.objects.keys())
                new_objs = after - before

                for obj_name in new_objs:
                    obj = bpy.data.objects[obj_name]
                    mark_asset(obj, 'props_context',
                               f"Imported from {f.name}",
                               ['prop', 'imported'])
                    imported += 1

            except Exception as e:
                log(f"Import error for {f.name}: {e}")

        self.report({'INFO'}, f"Imported {imported} prop(s)")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class BLENDERITE_OT_build_asset_library(bpy.types.Operator):
    """Run the asset library generator script to build blenderite_assets.blend"""
    bl_idname = "blenderite.build_asset_library"
    bl_label = "Build Asset Library"
    bl_options = {'REGISTER'}

    def execute(self, context):
        script_path = os.path.join(_get_addon_assets_dir(), "build_asset_library.py")
        if not os.path.isfile(script_path):
            self.report({'ERROR'}, f"Generator script not found: {script_path}")
            return {'CANCELLED'}

        try:
            exec(open(script_path).read())
            self.report({'INFO'}, "Asset library built successfully!")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Build failed: {e}")
            return {'CANCELLED'}


# List of all operator classes
OPERATOR_CLASSES = [
    BLENDERITE_OT_create_studio,
    BLENDERITE_OT_create_materials,
    BLENDERITE_OT_create_all,
    BLENDERITE_OT_set_lighting,
    BLENDERITE_OT_set_background,
    BLENDERITE_OT_quick_render,
    BLENDERITE_OT_show_instructions,
    BLENDERITE_OT_load_hdri,
    BLENDERITE_OT_rotate_hdri,
    BLENDERITE_OT_reset_hdri_rotation,
    BLENDERITE_OT_set_hdri_strength,
    BLENDERITE_OT_remove_hdri,
    BLENDERITE_OT_toggle_hdri_background,
    BLENDERITE_OT_register_asset_library,
    BLENDERITE_OT_register_custom_library,
    BLENDERITE_OT_import_pbr_textures,
    BLENDERITE_OT_import_prop,
    BLENDERITE_OT_build_asset_library,
]


def register():
    for cls in OPERATOR_CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(OPERATOR_CLASSES):
        bpy.utils.unregister_class(cls)
