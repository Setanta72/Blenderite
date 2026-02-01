# Changelog

All notable changes to Blenderite will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
