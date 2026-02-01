# SPDX-License-Identifier: GPL-3.0-or-later
# Blenderite - Product Visualisation Studio for Blender

"""
Studio creation module - creates lighting, camera, ground plane, and environment.
"""

import bpy
from .config import TEMPLATES, log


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
        cycles_prefs = bpy.context.preferences.addons.get('cycles')
        if not cycles_prefs:
            log("Cycles addon not available")
            return False

        prefs = cycles_prefs.preferences
        compute_types = ['OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI']

        for compute_type in compute_types:
            try:
                prefs.compute_device_type = compute_type
                if hasattr(prefs, 'get_devices'):
                    prefs.get_devices()

                gpu_found = False
                for device in prefs.devices:
                    if device.type != 'CPU':
                        device.use = True
                        gpu_found = True
                        log(f"GPU enabled: {device.name} ({compute_type})")
                    else:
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


def setup_render(template):
    """Configure render settings for product visualisation."""
    scene = bpy.context.scene
    T = TEMPLATES[template]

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

    # Denoising
    try:
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
        scene.cycles.use_preview_denoising = True
        scene.cycles.preview_denoiser = 'OPENIMAGEDENOISE'
    except:
        pass

    # Colour management (AgX for Blender 3.6+)
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'High Contrast'
        scene.view_settings.exposure = -0.5
    except:
        try:
            scene.view_settings.view_transform = 'Filmic'
        except:
            pass

    log("Render settings configured")


def create_studio(template):
    """Create the studio environment with lights, camera, and ground."""
    scene = bpy.context.scene
    T = TEMPLATES[template]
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

    mat_shadow = bpy.data.materials.new(name="Shadow_Catcher_Mat")
    mat_shadow.use_nodes = True
    bsdf = mat_shadow.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
        bsdf.inputs['Roughness'].default_value = 0.5
    shadow_catcher.data.materials.append(mat_shadow)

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

    # Hide right-hand lights by default
    hide_collection_in_view_layer("Lights_Right")
    log("Lighting rigs created: toggle Lights_Left/Lights_Right in Outliner")

    # --- Reference Object (Suzanne) ---
    ref_size = 0.15 * scale
    bpy.ops.mesh.primitive_monkey_add(size=ref_size, location=(0, 0, ref_size * 0.6))
    ref = bpy.context.active_object
    ref.name = "Reference_Suzanne"
    bpy.ops.object.shade_smooth()

    mod = ref.modifiers.new(name="Subdivision", type='SUBSURF')
    mod.levels = 2
    mod.render_levels = 2

    log("Studio environment created")


def find_layer_collection(layer_coll, name):
    """Recursively find a layer collection by name."""
    if layer_coll.collection.name == name:
        return layer_coll
    for child in layer_coll.children:
        result = find_layer_collection(child, name)
        if result:
            return result
    return None


def hide_collection_in_view_layer(collection_name):
    """Hide a collection in viewport and render."""
    view_layer = bpy.context.view_layer
    layer_coll = find_layer_collection(view_layer.layer_collection, collection_name)
    if layer_coll:
        layer_coll.hide_viewport = True
    # Also hide the collection itself for render
    coll = bpy.data.collections.get(collection_name)
    if coll:
        coll.hide_render = True


def show_collection_in_view_layer(collection_name):
    """Show a collection in viewport and render."""
    view_layer = bpy.context.view_layer
    layer_coll = find_layer_collection(view_layer.layer_collection, collection_name)
    if layer_coll:
        layer_coll.hide_viewport = False
    # Also show the collection for render
    coll = bpy.data.collections.get(collection_name)
    if coll:
        coll.hide_render = False


def set_lighting_mode(mode):
    """Set lighting configuration: 'LEFT', 'RIGHT', 'BOTH'. Affects both viewport and render."""
    if mode == 'LEFT':
        show_collection_in_view_layer("Lights_Left")
        hide_collection_in_view_layer("Lights_Right")
    elif mode == 'RIGHT':
        hide_collection_in_view_layer("Lights_Left")
        show_collection_in_view_layer("Lights_Right")
    elif mode == 'BOTH':
        show_collection_in_view_layer("Lights_Left")
        show_collection_in_view_layer("Lights_Right")
    log(f"Lighting set to: {mode}")


def set_background_mode(mode):
    """Set background mode: 'WHITE' or 'TRANSPARENT'."""
    ground = bpy.data.objects.get("Ground_Plane")
    shadow = bpy.data.objects.get("Shadow_Catcher")
    scene = bpy.context.scene

    if mode == 'WHITE':
        if ground:
            ground.hide_viewport = False
            ground.hide_render = False
        if shadow:
            shadow.hide_viewport = True
            shadow.hide_render = True
        scene.render.film_transparent = False
    elif mode == 'TRANSPARENT':
        if ground:
            ground.hide_viewport = True
            ground.hide_render = True
        if shadow:
            shadow.hide_viewport = False
            shadow.hide_render = False
        scene.render.film_transparent = True

    log(f"Background set to: {mode}")


def setup_workspace():
    """Configure the UI for product visualisation workflow."""
    layout_ws = bpy.data.workspaces.get("Layout")
    if not layout_ws:
        log("Layout workspace not found")
        return

    layout_screen = layout_ws.screens[0] if layout_ws.screens else None
    if not layout_screen:
        log("Layout screen not found")
        return

    # Find all VIEW_3D areas
    view3d_areas = [a for a in layout_screen.areas if a.type == 'VIEW_3D']
    view3d_areas.sort(key=lambda a: a.x)

    if view3d_areas:
        # Left viewport: perspective view with material preview
        # Lock camera enabled so Numpad 0 lets user reframe the shot
        left_space = view3d_areas[0].spaces.active
        left_space.shading.type = 'MATERIAL'
        left_space.overlay.show_floor = True
        left_space.region_3d.view_perspective = 'PERSP'
        left_space.lock_camera = True  # Enables camera reframing when in camera view
        log("Left viewport set to perspective view (lock camera enabled)")

        # Right viewport (if exists): camera view
        if len(view3d_areas) >= 2:
            right_space = view3d_areas[-1].spaces.active
            right_space.region_3d.view_perspective = 'CAMERA'
            right_space.shading.type = 'MATERIAL'
            right_space.overlay.show_floor = False
            right_space.overlay.show_extras = False
            right_space.lock_camera = True
            log("Right viewport set to camera view with lock")

    # Switch to Layout workspace
    bpy.context.window.workspace = layout_ws
    log("Workspace configured")
