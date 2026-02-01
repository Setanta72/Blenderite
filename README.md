# Blenderite

**Product Visualisation Studio for Blender** — An open-source alternative to KeyShot for design students.

Blenderite sets up a complete product photography studio in Blender with one click: professional lighting, camera, materials library, and an intuitive control panel. Perfect for industrial design students who need quick, high-quality renders of their CAD models.

![Blender](https://img.shields.io/badge/Blender-3.6%2B-orange)
![License](https://img.shields.io/badge/License-GPL--3.0-blue)

---

## Two Ways to Use Blenderite

### 1. Addon (Recommended)
A proper Blender addon with an N-panel UI for easy control.

📁 **Location:** `blenderite_addon/`

**Installation:**
1. Download `blenderite_addon.zip` from [Releases](../../releases)
2. In Blender: **Edit → Preferences → Add-ons → Install...**
3. Select the zip file and enable the addon
4. Press **N** in the 3D viewport to find the Blenderite panel

### 2. Standalone Scripts
Single-file Python scripts you can run directly in Blender's Text Editor.

📁 **Location:** `scripts/`

| Script | Description |
|--------|-------------|
| `blenderite_RC2.py` | Complete studio + materials (run once to set up everything) |
| `blenderite_materials.py` | Materials library only (add materials to existing scene) |

**Usage:**
1. Open Blender
2. Switch to the **Scripting** workspace
3. Open the script file
4. Click **Run Script** (or press Alt+P)

---

## Features

- **One-Click Studio Setup** — Creates lights, camera, ground plane, and shadow catcher
- **Three Size Templates** — Small (jewellery), Medium (products), Large (furniture)
- **50+ Materials Library** — Plastics, metals, rubber, wood, fabric, glass, ceramics
- **N-Panel Controls** (addon) — Easy lighting and background switching
- **Camera Lock** — Navigate in camera view to reframe your shot
- **GPU Auto-Detection** — Automatically enables GPU rendering if available
- **Asset Browser Integration** — Drag-and-drop material application

---

## Quick Start

1. Create the studio (addon: click S/M/L | script: run the script)
2. **File → Import** your CAD model (STEP, OBJ, FBX, etc.)
3. Open the **Asset Browser** (Editor Type menu, bottom-left corner)
4. Drag materials from the Asset Browser onto your model
5. Press **Numpad 0** to see camera view (navigate to reframe)
6. Adjust lighting as needed
7. Press **F12** to render!

---

## Template Scales

| Template | Products | Camera | Use Case |
|----------|----------|--------|----------|
| **SMALL** | Earbuds, rings, USB drives | 85mm macro, shallow DoF | Jewellery, small electronics |
| **MEDIUM** | Kettles, drills, mice | 50mm standard | Most consumer products |
| **LARGE** | Furniture, bicycles | 35mm wide | Furniture, large items |

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| N | Toggle sidebar (Blenderite panel) |
| Numpad 0 | Camera view |
| Z | Shading pie menu (Material Preview) |
| F12 | Render |

---

## Materials Included

### Plastics
Rough (Black, White, Gray) • Satin (Black, White, Red, Blue, Green, Orange) • Glossy (Black, White) • Clear, Frosted, Smoked

### Metals
Aluminium (Satin, Polished) • Anodised (Black, Red, Blue, Gold) • Steel (Polished, Satin) • Chrome, Copper, Brass, Gold • Brushed Stainless (procedural)

### Rubber & Elastomers
Soft (Black, Gray) • TPU (Black, White) • Grip Textured • Silicone

### Special Materials
Wood (Walnut, Oak — procedural with grain) • Fabric (Woven Gray, Canvas Natural) • Ceramic (Gloss, Matte) • Glass (Clear, Frosted) • Marble • Speaker Grill • Hex Mesh Grill

---

## Repository Structure

```
Blenderite/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── blenderite_addon/          # Blender addon (recommended)
│   ├── __init__.py
│   ├── README.md
│   ├── core/
│   │   ├── config.py          # Templates & settings
│   │   ├── studio.py          # Studio creation
│   │   └── materials.py       # Material library
│   ├── operators/
│   └── panels/
└── scripts/                   # Standalone scripts
    ├── blenderite_RC2.py      # Full setup script
    └── blenderite_materials.py # Materials only
```

---

## Recommended CAD Export Settings

| Software | Format | Notes |
|----------|--------|-------|
| Fusion 360 | STEP | Default settings |
| SolidWorks | STEP AP214 | High quality tessellation |
| Rhino | OBJ | Mesh with normals |
| FreeCAD | STEP | Default settings |

---

## Requirements

- **Blender 3.6+** (tested up to 4.x)
- **No external dependencies** - pure Python + Blender API
- Works on any hardware (GPU auto-detected, falls back to CPU)

---

## Contributing

Contributions are welcome! Feel free to:
- Report bugs via [Issues](../../issues)
- Suggest new materials or features
- Submit Pull Requests

### Adding New Materials

See `blenderite_addon/core/materials.py` for examples:

```python
# Simple material
simple_material("Material_Name", (R, G, B, 1), roughness, metallic=0.0)

# Procedural material
mat = get_or_create_material("Material_Name")
nodes = mat.node_tree.nodes
# ... set up nodes ...
mark_asset(mat)
```

---

## License

**GNU General Public License v3.0** — see [LICENSE](LICENSE)

Blender addons must be GPL-compatible.

---

## Credits

Created by **Dr B** for undergraduate industrial design students.

Built with assistance from Claude (Anthropic).

---

*Blenderite - Making professional product visualisation accessible to everyone.*
