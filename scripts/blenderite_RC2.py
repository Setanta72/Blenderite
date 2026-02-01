"""
BLENDERITE RC2 - Product Visualisation Studio for Blender
==========================================================

HOW TO USE:
1. Open Blender
2. Go to Scripting workspace (or open a Text Editor panel)
3. Open this file (Text > Open)
4. Change TEMPLATE_TYPE below if needed
5. Click "Run Script" (or press Alt+P)
6. Import your CAD model (File > Import)
7. Select your model, then drag materials from the Asset Browser onto it
8. Delete Reference_Suzanne when done previewing materials

TEMPLATE OPTIONS:
- 'SMALL'  = Earbuds, rings, jewellery (macro setup with depth of field)
- 'MEDIUM' = Kettles, drills, mice (standard product photography)
- 'LARGE'  = Furniture, bicycles (wide cyclorama setup)

LIGHTING:
Both left-hand and right-hand lighting rigs are created. Toggle visibility
in the Outliner under Studio_Lights > Lights_Left or Lights_Right.

BACKGROUND:
Both Ground_Plane (solid white) and Shadow_Catcher (transparent) are created.
Ground_Plane is visible by default. Toggle in Outliner to switch between them.
"""

import bpy
import math

# ==============================================================================
# CONFIGURATION - CHANGE THESE TO SUIT YOUR NEEDS
# ==============================================================================

TEMPLATE_TYPE = 'MEDIUM'

# ==============================================================================
# TEMPLATE SETTINGS (Don't edit unless you know what you're doing)
# ==============================================================================
TEMPLATES = {
    'SMALL': {
        'scale': 0.1,
        'light_power': 0.05,
        'camera_lens': 85,
        'camera_distance': -0.3,
        'floor_size': 1,
        'dof_enabled': True,
        'clip_start': 0.001,
    },
    'MEDIUM': {
        'scale': 1.0,
        'light_power': 1.0,
        'camera_lens': 50,
        'camera_distance': -1.2,
        'floor_size': 10,
        'dof_enabled': False,
        'clip_start': 0.01,
    },
    'LARGE': {
        'scale': 10.0,
        'light_power': 25.0,
        'camera_lens': 35,
        'camera_distance': -5.0,
        'floor_size': 20,
        'dof_enabled': False,
        'clip_start': 0.01,
    },
}

# Get current template
T = TEMPLATES.get(TEMPLATE_TYPE, TEMPLATES['MEDIUM'])


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def log(message):
    """Print status message."""
    print(f"[BLENDERITE] {message}")


def cleanup_scene():
    """Remove all objects and purge orphan data."""
    # Ensure object mode
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    # Unlock and delete all objects
    for obj in bpy.data.objects:
        obj.hide_select = False

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

    # Purge orphan data
    for collection in [bpy.data.meshes, bpy.data.materials, bpy.data.node_groups,
                       bpy.data.lights, bpy.data.cameras]:
        for block in list(collection):
            if block.users == 0:
                collection.remove(block)


def detect_and_enable_gpu():
    """Check for GPU and enable if available. Returns True if GPU enabled."""
    try:
        # Get Cycles preferences
        cycles_prefs = bpy.context.preferences.addons.get('cycles')
        if not cycles_prefs:
            log("Cycles addon not available")
            return False

        prefs = cycles_prefs.preferences

        # Try each compute device type in order of preference
        compute_types = ['OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI']

        for compute_type in compute_types:
            try:
                # Set compute device type
                prefs.compute_device_type = compute_type

                # Refresh available devices (this populates prefs.devices)
                if hasattr(prefs, 'get_devices'):
                    prefs.get_devices()

                # Check if any GPU devices are available
                gpu_found = False
                for device in prefs.devices:
                    # Enable GPU devices, skip CPU
                    if device.type != 'CPU':
                        device.use = True
                        gpu_found = True
                        log(f"GPU enabled: {device.name} ({compute_type})")
                    else:
                        # Also enable CPU as fallback
                        device.use = True

                if gpu_found:
                    log(f"Using {compute_type} compute")
                    return True

            except (TypeError, AttributeError):
                continue
            except Exception:
                continue

        log("No GPU found, using CPU rendering")
        return False

    except Exception as e:
        log(f"GPU detection skipped: {e}")
        return False


def setup_render():
    """Configure render settings for product visualisation."""
    scene = bpy.context.scene

    # Units
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.unit_settings.scale_length = 1.0

    # Render engine
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 128
    scene.cycles.preview_samples = 16
    scene.render.film_transparent = True

    # Try GPU first, fall back to CPU
    if detect_and_enable_gpu():
        scene.cycles.device = 'GPU'
    else:
        scene.cycles.device = 'CPU'

    # Denoising (with fallback for older Blender)
    try:
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
        scene.cycles.use_preview_denoising = True
        scene.cycles.preview_denoiser = 'OPENIMAGEDENOISE'
    except:
        pass

    # Colour management (AgX for Blender 3.6+, falls back gracefully)
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'High Contrast'
        scene.view_settings.exposure = -0.5
    except:
        try:
            scene.view_settings.view_transform = 'Filmic'
        except:
            pass


# ==============================================================================
# STUDIO ENVIRONMENT
# ==============================================================================

def create_studio():
    """Create the studio environment with lights, camera, and ground."""
    scene = bpy.context.scene
    scale = T['scale']

    # Create collections
    coll_lights = bpy.data.collections.new("Studio_Lights")
    coll_lights_left = bpy.data.collections.new("Lights_Left")
    coll_lights_right = bpy.data.collections.new("Lights_Right")
    coll_env = bpy.data.collections.new("Environment")

    scene.collection.children.link(coll_lights)
    scene.collection.children.link(coll_env)
    coll_lights.children.link(coll_lights_left)
    coll_lights.children.link(coll_lights_right)

    # --- Light Target ---
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0.1 * scale))
    target = bpy.context.active_object
    target.name = "Light_Target"
    target.scale = (0.5 * scale, 0.5 * scale, 0.5 * scale)

    for coll in target.users_collection:
        coll.objects.unlink(target)
    coll_env.objects.link(target)

    # --- Ground Plane (solid white - visible by default) ---
    bpy.ops.mesh.primitive_plane_add(size=T['floor_size'], location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground_Plane"
    ground.is_shadow_catcher = False

    # White ground material
    mat_ground = bpy.data.materials.new(name="Ground_White_Mat")
    mat_ground.use_nodes = True
    bsdf = mat_ground.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.9, 0.9, 0.9, 1)
        bsdf.inputs['Roughness'].default_value = 0.5
    ground.data.materials.append(mat_ground)

    for coll in ground.users_collection:
        coll.objects.unlink(ground)
    coll_env.objects.link(ground)

    # --- Shadow Catcher (transparent - hidden by default) ---
    bpy.ops.mesh.primitive_plane_add(size=T['floor_size'], location=(0, 0, 0))
    shadow_catcher = bpy.context.active_object
    shadow_catcher.name = "Shadow_Catcher"
    shadow_catcher.is_shadow_catcher = True

    # Shadow catcher material
    mat_shadow = bpy.data.materials.new(name="Shadow_Catcher_Mat")
    mat_shadow.use_nodes = True
    bsdf = mat_shadow.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
        bsdf.inputs['Roughness'].default_value = 0.5
    shadow_catcher.data.materials.append(mat_shadow)

    # Hide shadow catcher by default (user toggles in Outliner)
    shadow_catcher.hide_viewport = True
    shadow_catcher.hide_render = True

    for coll in shadow_catcher.users_collection:
        coll.objects.unlink(shadow_catcher)
    coll_env.objects.link(shadow_catcher)

    log("Ground_Plane visible, Shadow_Catcher hidden - toggle in Outliner")

    # --- Camera ---
    cam_dist = T['camera_distance']
    bpy.ops.object.camera_add(location=(0, cam_dist, abs(cam_dist) / 2))
    cam = bpy.context.active_object
    cam.name = "Camera_Main"
    cam.data.lens = T['camera_lens']
    cam.data.clip_start = T['clip_start']
    cam.data.clip_end = 100 * scale

    # Make camera display smaller (less visual distraction)
    cam.data.display_size = 0.1 * scale

    # Depth of field for macro
    if T['dof_enabled']:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = target
        cam.data.dof.aperture_fstop = 2.8

    # Point camera at target
    constraint = cam.constraints.new(type='TRACK_TO')
    constraint.target = target
    constraint.track_axis = 'TRACK_NEGATIVE_Z'
    constraint.up_axis = 'UP_Y'

    scene.camera = cam

    for coll in cam.users_collection:
        coll.objects.unlink(cam)
    coll_env.objects.link(cam)

    # --- Lights ---
    def add_light(name, energy, size, location, collection):
        loc = (location[0] * scale, location[1] * scale, location[2] * scale)
        bpy.ops.object.light_add(type='AREA', location=loc)
        light = bpy.context.active_object
        light.name = name
        light.data.energy = energy * T['light_power']
        light.data.shape = 'RECTANGLE'
        light.data.size = size[0] * scale
        light.data.size_y = size[1] * scale

        # Point at target
        const = light.constraints.new(type='TRACK_TO')
        const.target = target
        const.track_axis = 'TRACK_NEGATIVE_Z'
        const.up_axis = 'UP_Y'

        for coll in light.users_collection:
            coll.objects.unlink(light)
        collection.objects.link(light)

        return light

    # LEFT-HAND LIGHTING (key light on left) - enabled by default
    add_light("Key_Left", 80, (1.0, 1.0), (-1.0, -1.0, 1.5), coll_lights_left)
    add_light("Fill_Left", 30, (2.0, 2.0), (1.5, -0.5, 1.0), coll_lights_left)
    add_light("Rim_Left", 100, (2.0, 0.5), (0, 1.0, 1.5), coll_lights_left)

    # RIGHT-HAND LIGHTING (key light on right) - hidden by default
    add_light("Key_Right", 80, (1.0, 1.0), (1.0, -1.0, 1.5), coll_lights_right)
    add_light("Fill_Right", 30, (2.0, 2.0), (-1.5, -0.5, 1.0), coll_lights_right)
    add_light("Rim_Right", 100, (2.0, 0.5), (0, 1.0, 1.5), coll_lights_right)

    # Hide right-hand lights by default (user can toggle in Outliner)
    # Use hide_viewport instead of exclude so lights still exist but are just turned off
    def hide_collection_in_view_layer(collection_name):
        """Hide a collection in the view layer (but don't exclude it)."""
        view_layer = bpy.context.view_layer

        def find_layer_collection(layer_coll, name):
            if layer_coll.collection.name == name:
                return layer_coll
            for child in layer_coll.children:
                result = find_layer_collection(child, name)
                if result:
                    return result
            return None

        layer_coll = find_layer_collection(view_layer.layer_collection, collection_name)
        if layer_coll:
            # Hide in viewport but keep in scene (user can toggle with eye icon)
            layer_coll.hide_viewport = True

    hide_collection_in_view_layer("Lights_Right")
    log("Lighting rigs created: toggle Lights_Left/Lights_Right in Outliner")

    # --- Reference Object (Suzanne monkey head for material preview) ---
    ref_size = 0.15 * scale
    bpy.ops.mesh.primitive_monkey_add(size=ref_size, location=(0, 0, ref_size * 0.6))
    ref = bpy.context.active_object
    ref.name = "Reference_Suzanne"

    # Apply smooth shading
    bpy.ops.object.shade_smooth()

    # Add subdivision surface modifier for smoother surface
    mod = ref.modifiers.new(name="Subdivision", type='SUBSURF')
    mod.levels = 2
    mod.render_levels = 2

    log("Studio environment created")


# ==============================================================================
# MATERIAL LIBRARY
# ==============================================================================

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
                pixels.extend([0.0, 0.0, 0.0, 0.0])
            else:
                pixels.extend([0.15, 0.15, 0.15, 1.0])

    img.pixels = pixels
    img.pack()
    return img


def create_hex_pattern_image(name="hex_grill_pattern", size=512, hex_radius=0.42, grid_size=12):
    """
    Generate a hexagonal honeycomb pattern image for mesh grill alpha.
    """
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

    # --- Procedural Walnut Wood (improved grain bump) ---
    mat = get_or_create_material("Wood_Walnut")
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

    # Color settings - stretched along grain
    mapping_color.inputs['Scale'].default_value = (8.0, 1.0, 1.0)
    noise_color.inputs['Scale'].default_value = 12.0
    noise_color.inputs['Detail'].default_value = 5.0
    noise_color.inputs['Distortion'].default_value = 1.5

    # Color ramp for walnut tones
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.08, 0.03, 0.01, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.18, 0.08, 0.03, 1)

    # Bump settings - wave for grain lines
    mapping_bump.inputs['Scale'].default_value = (1.0, 20.0, 1.0)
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
    mix_bump.inputs['Factor'].default_value = 0.3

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

    # --- Procedural Oak Wood (improved grain bump) ---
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
    ramp.color_ramp.elements[0].color = (0.35, 0.22, 0.12, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.55, 0.38, 0.22, 1)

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

    # --- Speaker Grill (Perforated Metal with bitmap dot pattern) ---
    mat = get_or_create_material("Metal_Speaker_Grill")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # Generate dot pattern image
    dot_image = create_dot_pattern_image(
        name="speaker_grill_dots",
        size=512,
        dot_radius=0.38,
        grid_size=20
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

    # Scale the pattern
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

    # --- Hexagonal Mesh Grill (Honeycomb perforated metal) ---
    mat = get_or_create_material("Metal_Hex_Grill")
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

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

    # --- Woven Fabric (Procedural cotton/linen weave) ---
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

    # --- Canvas Fabric (Heavier weave with coarse texture) ---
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
    ramp.color_ramp.elements[0].color = (0.50, 0.45, 0.35, 1)  # Darker natural
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.65, 0.58, 0.45, 1)  # Lighter natural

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

    # Generate previews
    generate_material_previews()

    log(f"Created {len([m for m in bpy.data.materials if m.asset_data])} asset materials")


# ==============================================================================
# UI SETUP
# ==============================================================================

def setup_asset_browser_delayed():
    """
    Timer callback to set the bottom panel to Asset Browser.
    This runs AFTER the workspace switch has completed, ensuring the Layout
    tab is the active context when the UI change happens.
    """
    try:
        # Now that Layout is active, we can access the current screen's areas
        screen = bpy.context.window.screen

        # Find the bottommost area (usually Timeline in Layout workspace)
        areas_by_y = sorted(screen.areas, key=lambda a: a.y)
        bottom_area = None

        for area in areas_by_y:
            if area.type in ['DOPESHEET_EDITOR', 'TIMELINE', 'GRAPH_EDITOR', 'NLA_EDITOR']:
                bottom_area = area
                break

        if not bottom_area:
            for area in areas_by_y:
                if area.type != 'VIEW_3D':
                    bottom_area = area
                    break

        if bottom_area:
            bottom_area.type = 'FILE_BROWSER'
            bottom_area.ui_type = 'ASSETS'
            log("Asset Browser set as bottom panel (delayed)")

    except Exception as e:
        log(f"Asset Browser setup note: {e}")

    # Return None to unregister the timer (run only once)
    return None


def setup_workspace():
    """Configure the UI for product visualisation workflow."""

    # Get the Layout workspace data block directly (bypasses context issues)
    layout_ws = bpy.data.workspaces.get("Layout")
    if not layout_ws:
        log("Layout workspace not found")
        return

    # Get the Layout screen from the data block (not from context)
    layout_screen = layout_ws.screens[0] if layout_ws.screens else None
    if not layout_screen:
        log("Layout screen not found")
        return

    # --- Configure 3D views using data block access ---
    # Find all VIEW_3D areas in the Layout screen
    view3d_areas = [a for a in layout_screen.areas if a.type == 'VIEW_3D']
    view3d_areas.sort(key=lambda a: a.x)

    # Configure viewports if we have at least one
    if view3d_areas:
        # First/left viewport: perspective view with material preview
        left_space = view3d_areas[0].spaces.active
        left_space.shading.type = 'MATERIAL'
        left_space.overlay.show_floor = True
        # Ensure left viewport is in PERSPECTIVE view (not camera)
        left_space.region_3d.view_perspective = 'PERSP'
        left_space.lock_camera = False
        log("Left viewport set to perspective view with material preview")

        # If there's a second viewport, set it up as camera view
        if len(view3d_areas) >= 2:
            right_space = view3d_areas[-1].spaces.active
            right_space.region_3d.view_perspective = 'CAMERA'
            right_space.shading.type = 'MATERIAL'
            right_space.overlay.show_floor = False
            right_space.overlay.show_extras = False

            # Lock camera to view - using data block access this works!
            right_space.lock_camera = True
            log("Right viewport set to camera view with lock")

    # Switch to Layout workspace
    bpy.context.window.workspace = layout_ws

    # Register a timer to set up Asset Browser AFTER workspace switch completes
    # The 0.1 second delay ensures the Layout tab is fully active
    bpy.app.timers.register(setup_asset_browser_delayed, first_interval=0.1)

    log("Workspace configured")
    log("Tip: Toggle Lights_Left/Lights_Right visibility in Outliner")


# ==============================================================================
# INSTRUCTIONS
# ==============================================================================

INSTRUCTIONS_TEXT = """
================================================================================
BLENDERITE RC2 - QUICK START GUIDE
================================================================================

WHAT JUST HAPPENED?
-------------------
Blenderite has set up a complete product visualisation studio:
  • Studio lighting (left and right rigs)
  • Camera with tracking
  • Ground plane and shadow catcher
  • 45+ production-ready materials
  • Reference object (Suzanne) for material preview

WORKFLOW
--------
1. IMPORT YOUR MODEL
   File > Import > [Your CAD format]
   Supported: OBJ, FBX, STL, STEP, glTF, etc.

2. APPLY MATERIALS
   • Open the Asset Browser (bottom panel)
   • Select your model (or part of it)
   • Drag a material onto the selected object

3. FRAME YOUR SHOT
   • Use the RIGHT viewport (camera view)
   • Navigate to move the camera (it's locked to view)
   • Use scroll wheel to zoom

4. RENDER
   Press F12 for final render
   Press Z > Rendered for viewport preview

LIGHTING OPTIONS
----------------
Two lighting rigs are provided:
  • Lights_Left: Key light on left (enabled by default)
  • Lights_Right: Key light on right (disabled by default)

Toggle in Outliner: Click the eye icon next to the collection name.
For dramatic lighting, try enabling both at reduced intensity.

BACKGROUND OPTIONS
------------------
Two ground options in the Environment collection:
  • Ground_Plane: Solid white surface (visible by default)
  • Shadow_Catcher: Transparent with shadows only

Toggle in Outliner to switch between them.
Tip: Use Shadow_Catcher for transparent PNG renders.

MATERIAL CATEGORIES
-------------------
  • Plastics: Rough, satin, glossy, clear, frosted
  • Metals: Aluminium, steel, chrome, anodised, brass, copper, gold
  • Rubber: Soft, TPU, silicone, textured grip
  • Wood: Walnut, oak (procedural with grain)
  • Other: Ceramic, glass, marble, fabric, speaker grills

TIPS
----
  • Delete Reference_Suzanne after previewing materials
  • Materials use Object coordinates - no UV unwrap needed
  • Press Numpad 0 to jump to camera view
  • Press N to open the sidebar with view options

TROUBLESHOOTING
---------------
  • Materials look black? Check Cycles is enabled (Render Properties)
  • GPU not detected? Check Edit > Preferences > System
  • Asset Browser empty? Make sure you're in the Layout workspace

================================================================================
View this guide anytime: Look for "Blenderite_Instructions" in the Text Editor
================================================================================
"""


def create_instructions_text():
    """Create a Text datablock with instructions that users can view."""
    text_name = "Blenderite_Instructions"

    # Remove existing if present
    if text_name in bpy.data.texts:
        bpy.data.texts.remove(bpy.data.texts[text_name])

    # Create new text block
    text = bpy.data.texts.new(text_name)
    text.write(INSTRUCTIONS_TEXT)

    log(f"Instructions created - view in Text Editor: '{text_name}'")
    return text


def show_info_popup():
    """Show a brief info message after setup."""
    def draw_popup(self, context):
        layout = self.layout
        layout.label(text="Setup complete! Press N to open the Blenderite panel.")
        layout.separator()
        layout.label(text="Quick Start:")
        layout.label(text="  1. Import your CAD model (File > Import)")
        layout.label(text="  2. Drag materials from Asset Browser onto model")
        layout.label(text="  3. Use Blenderite panel (N-key) for lighting")
        layout.label(text="  4. Press F12 to render")
        layout.separator()
        layout.label(text="Tip: The Blenderite panel is in the right sidebar (N-key)")

    bpy.context.window_manager.popup_menu(draw_popup, title="Blenderite RC2", icon='INFO')


# ==============================================================================
# N-PANEL UI
# ==============================================================================

class BLENDERITE_OT_reset_studio(bpy.types.Operator):
    """Reset the Blenderite studio to default state"""
    bl_idname = "blenderite.reset_studio"
    bl_label = "Reset Studio"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        main()
        return {'FINISHED'}


class BLENDERITE_OT_set_template(bpy.types.Operator):
    """Set the studio template size"""
    bl_idname = "blenderite.set_template"
    bl_label = "Set Template"
    bl_options = {'REGISTER', 'UNDO'}

    template: bpy.props.EnumProperty(
        name="Template",
        items=[
            ('SMALL', "Small", "Earbuds, rings, jewellery"),
            ('MEDIUM', "Medium", "Kettles, drills, mice"),
            ('LARGE', "Large", "Furniture, bicycles"),
        ],
        default='MEDIUM'
    )

    def execute(self, context):
        global TEMPLATE_TYPE, T
        TEMPLATE_TYPE = self.template
        T = TEMPLATES[TEMPLATE_TYPE]
        main()
        self.report({'INFO'}, f"Template set to {self.template}")
        return {'FINISHED'}


class BLENDERITE_OT_set_lighting(bpy.types.Operator):
    """Set lighting configuration"""
    bl_idname = "blenderite.set_lighting"
    bl_label = "Set Lighting"
    bl_options = {'REGISTER', 'UNDO'}

    mode: bpy.props.EnumProperty(
        name="Lighting",
        items=[
            ('LEFT', "Left Only", "Left-hand lighting"),
            ('RIGHT', "Right Only", "Right-hand lighting"),
            ('BOTH', "Both Sides", "Two-sided lighting"),
            ('THREE_POINT', "3-Point", "Classic three-point setup"),
        ],
        default='LEFT'
    )

    def execute(self, context):
        view_layer = context.view_layer

        def find_layer_collection(layer_coll, name):
            if layer_coll.name == name:
                return layer_coll
            for child in layer_coll.children:
                found = find_layer_collection(child, name)
                if found:
                    return found
            return None

        left_coll = find_layer_collection(view_layer.layer_collection, "Lights_Left")
        right_coll = find_layer_collection(view_layer.layer_collection, "Lights_Right")

        if self.mode == 'LEFT':
            if left_coll: left_coll.hide_viewport = False
            if right_coll: right_coll.hide_viewport = True
        elif self.mode == 'RIGHT':
            if left_coll: left_coll.hide_viewport = True
            if right_coll: right_coll.hide_viewport = False
        elif self.mode == 'BOTH':
            if left_coll: left_coll.hide_viewport = False
            if right_coll: right_coll.hide_viewport = False
        elif self.mode == 'THREE_POINT':
            # For 3-point, use left as key, enable fill from right
            if left_coll: left_coll.hide_viewport = False
            if right_coll: right_coll.hide_viewport = False

        self.report({'INFO'}, f"Lighting: {self.mode}")
        return {'FINISHED'}


class BLENDERITE_OT_set_background(bpy.types.Operator):
    """Set background mode"""
    bl_idname = "blenderite.set_background"
    bl_label = "Set Background"
    bl_options = {'REGISTER', 'UNDO'}

    mode: bpy.props.EnumProperty(
        name="Background",
        items=[
            ('WHITE', "White Floor", "Solid white ground plane"),
            ('TRANSPARENT', "Transparent", "Shadow catcher for compositing"),
            ('GRADIENT', "Gradient", "Subtle gradient background"),
        ],
        default='WHITE'
    )

    def execute(self, context):
        ground = bpy.data.objects.get("Ground_Plane")
        shadow = bpy.data.objects.get("Shadow_Catcher")

        if self.mode == 'WHITE':
            if ground: ground.hide_viewport = False; ground.hide_render = False
            if shadow: shadow.hide_viewport = True; shadow.hide_render = True
            context.scene.render.film_transparent = False
        elif self.mode == 'TRANSPARENT':
            if ground: ground.hide_viewport = True; ground.hide_render = True
            if shadow: shadow.hide_viewport = False; shadow.hide_render = False
            context.scene.render.film_transparent = True
        elif self.mode == 'GRADIENT':
            if ground: ground.hide_viewport = False; ground.hide_render = False
            if shadow: shadow.hide_viewport = True; shadow.hide_render = True
            context.scene.render.film_transparent = False
            # Could add gradient world shader here in future

        self.report({'INFO'}, f"Background: {self.mode}")
        return {'FINISHED'}


class BLENDERITE_OT_quick_render(bpy.types.Operator):
    """Render the current view"""
    bl_idname = "blenderite.quick_render"
    bl_label = "Quick Render"

    def execute(self, context):
        bpy.ops.render.render('INVOKE_DEFAULT')
        return {'FINISHED'}


class BLENDERITE_OT_show_instructions(bpy.types.Operator):
    """Show Blenderite instructions"""
    bl_idname = "blenderite.show_instructions"
    bl_label = "Show Instructions"

    def execute(self, context):
        show_info_popup()
        return {'FINISHED'}


class BLENDERITE_PT_main_panel(bpy.types.Panel):
    """Blenderite control panel in the N-panel sidebar"""
    bl_label = "Blenderite"
    bl_idname = "BLENDERITE_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Blenderite'

    def draw(self, context):
        layout = self.layout

        # Header with version
        box = layout.box()
        box.label(text="Product Visualisation Studio", icon='CAMERA_DATA')

        # Template Selection
        layout.label(text="Template Size:", icon='GRID_FOUR')
        row = layout.row(align=True)
        op = row.operator("blenderite.set_template", text="S")
        op.template = 'SMALL'
        op = row.operator("blenderite.set_template", text="M")
        op.template = 'MEDIUM'
        op = row.operator("blenderite.set_template", text="L")
        op.template = 'LARGE'

        layout.separator()

        # Lighting Controls
        layout.label(text="Lighting:", icon='LIGHT')
        col = layout.column(align=True)
        op = col.operator("blenderite.set_lighting", text="Left Only", icon='TRIA_LEFT')
        op.mode = 'LEFT'
        op = col.operator("blenderite.set_lighting", text="Right Only", icon='TRIA_RIGHT')
        op.mode = 'RIGHT'
        op = col.operator("blenderite.set_lighting", text="Both Sides", icon='ARROW_LEFTRIGHT')
        op.mode = 'BOTH'

        layout.separator()

        # Background Controls
        layout.label(text="Background:", icon='IMAGE_BACKGROUND')
        col = layout.column(align=True)
        op = col.operator("blenderite.set_background", text="White Floor", icon='MESH_PLANE')
        op.mode = 'WHITE'
        op = col.operator("blenderite.set_background", text="Transparent", icon='GHOST_ENABLED')
        op.mode = 'TRANSPARENT'

        layout.separator()

        # Quick Actions
        layout.label(text="Actions:", icon='PLAY')
        layout.operator("blenderite.quick_render", text="Render (F12)", icon='RENDER_STILL')
        layout.operator("blenderite.reset_studio", text="Reset Studio", icon='FILE_REFRESH')

        layout.separator()

        # Help
        layout.operator("blenderite.show_instructions", text="Quick Start Guide", icon='HELP')


# Classes to register
BLENDERITE_CLASSES = [
    BLENDERITE_OT_reset_studio,
    BLENDERITE_OT_set_template,
    BLENDERITE_OT_set_lighting,
    BLENDERITE_OT_set_background,
    BLENDERITE_OT_quick_render,
    BLENDERITE_OT_show_instructions,
    BLENDERITE_PT_main_panel,
]


def register_panel():
    """Register the Blenderite panel and operators."""
    for cls in BLENDERITE_CLASSES:
        try:
            bpy.utils.register_class(cls)
        except ValueError:
            # Already registered
            pass
    log("Blenderite panel registered - find it in the N-panel sidebar (press N)")


def unregister_panel():
    """Unregister the Blenderite panel and operators."""
    for cls in reversed(BLENDERITE_CLASSES):
        try:
            bpy.utils.unregister_class(cls)
        except RuntimeError:
            pass


# ==============================================================================
# MAIN
# ==============================================================================

def main():
    """Run the complete Blenderite setup."""
    log(f"Starting {TEMPLATE_TYPE} template setup...")
    log("=" * 50)

    cleanup_scene()
    setup_render()
    create_studio()
    create_materials()
    setup_workspace()
    create_instructions_text()
    register_panel()

    log("=" * 50)
    log("SETUP COMPLETE!")
    log("=" * 50)
    log("")
    log(">>> Press N to open the Blenderite sidebar panel <<<")
    log("")
    log("QUICK START:")
    log("1. Import your CAD model (File > Import)")
    log("2. Drag materials from Asset Browser onto model")
    log("3. Use the Blenderite panel (N-key) for lighting & background")
    log("4. Press F12 to render!")
    log("")
    log("The Blenderite panel gives you quick access to:")
    log("- Template size (Small/Medium/Large)")
    log("- Lighting presets (Left/Right/Both)")
    log("- Background (White floor/Transparent)")
    log("- Quick render button")

    # Show popup with quick info
    try:
        show_info_popup()
    except:
        pass  # Popup may fail in some contexts


# Run it!
if __name__ == "__main__":
    main()
