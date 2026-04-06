# Changelog

All notable changes to Blenderite will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2026-04-06

### Added
- **HDRI Environment Lighting** with N-panel controls:
  - Load .hdr/.exr files via file browser
  - Rotate HDRI with fine (5 degree) and coarse (15 degree) steps
  - Adjustable strength slider with real-time feedback
  - Toggle HDRI background visibility (keeps lighting/reflections)
  - Remove HDRI to revert to plain background
- **Asset Library System** for persistent, browsable material and prop libraries:
  - Asset library generator script (`build_asset_library.py`) creates `blenderite_assets.blend`
  - 100+ materials organised into catalogs (Plastics, Metals, Rubber, Wood, Fabric, etc.)
  - 12 basic 3D props (USB-C port, buttons, switches, knobs, screws, phone, pen, coffee cup, desk, reference hand)
  - One-click library registration in Blender preferences
  - Support for custom user libraries
- **PBR Texture Importer**: auto-detects map types from filename suffixes and builds complete Principled BSDF node trees
- **3D Prop Importer**: imports FBX, OBJ, GLTF, STL files and marks them as assets
- **Expanded material range** (v1 materials plus):
  - Scratched plastics (black, white, grey)
  - EDM/spark eroded textures (Fine/Medium/Coarse VDI grades)
  - Soft-touch coatings (black, grey, navy)
  - Extended anodized colours (8 colours)
  - Carbon fibre (glossy and matte)
  - Leather (black, brown, tan)
  - Cork, felt, mesh fabric
  - Terrazzo, black marble
  - Extended LED emissives (8 colours including cyan, purple, warm white)
  - Extended tinted transparent plastics
  - Rose gold, bronze, titanium, nickel metals
  - Gorilla Glass, tinted glass

### Fixed
- Diamond knurl grip: replaced invalid `ShaderNodeMix.blend_type` with `ShaderNodeMath` MULTIPLY (Blender 4.x compatibility)
- Sheen Tint: now tries colour tuple first for Blender 4.x, falls back to float for 3.x
- `blend_method`/`shadow_method`: wrapped in `hasattr` checks (removed in Blender 4.0 EEVEE Next)
- Material preview generation: now uses timer-based batch system for reliable thumbnail creation

### Changed
- Minimum Blender version raised to 4.0
- Version bumped to 2.0.0

---

## [1.0.0] - 2026-02-01

### Added
- Initial release as a proper Blender addon
- **N-Panel UI** with Setup, Lighting, Background, and Render sections
- **Three size templates**: Small (jewellery), Medium (products), Large (furniture)
- **50+ materials library** including:
  - Plastics (rough, satin, glossy, clear, frosted, smoked)
  - Metals (aluminium, steel, chrome, anodised, copper, brass, gold)
  - Rubber & elastomers (soft, TPU, grip textured, silicone)
  - Procedural woods (Walnut, Oak with grain bump)
  - Procedural fabrics (Woven Gray, Canvas Natural)
  - Ceramics and glass
  - Marble (procedural)
  - Speaker grill and hex mesh grill (perforated metals)
- **Lighting controls**: Left, Right, Both (affects viewport AND render)
- **Background controls**: White floor, Transparent (shadow catcher)
- **Camera lock to view** for easy shot reframing
- **GPU auto-detection** for faster rendering
- **Quick Start Guide** popup with keyboard shortcuts
- **Asset Browser integration** instructions

### Technical
- Modular addon structure (core, operators, panels)
- Blender 3.6+ and 4.x compatible
- GPL-3.0 license (required for Blender addons)

---

## Pre-release History

### RC2 (Script Version)
- Fixed camera lock to view
- Fixed right lights visibility (hide_viewport instead of exclude)
- Added instructions text block
- Fixed wood grain bump mapping
- Added speaker grill with bitmap dot pattern
- Added hex mesh grill material
- Added procedural fabric materials

### RC1 (Script Version)
- Initial script-based implementation
- Basic studio setup with lighting rigs
- Simple material library
