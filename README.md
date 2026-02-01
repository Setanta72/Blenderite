# Blenderite

**Product Visualisation Studio for Blender** — An open-source alternative to KeyShot for design students.

Blenderite sets up a complete product photography studio in Blender with one click: professional lighting, camera, materials library, and an intuitive control panel. Perfect for industrial design students who need quick, high-quality renders of their CAD models.

![Blender](https://img.shields.io/badge/Blender-3.6%2B-orange)
![License](https://img.shields.io/badge/License-GPL--3.0-blue)

---

## Features

- **One-Click Studio Setup** — Creates lights, camera, ground plane, and shadow catcher
- **Three Size Templates** — Small (jewellery), Medium (products), Large (furniture)
- **50+ Materials Library** — Plastics, metals, rubber, wood, fabric, glass, ceramics
- **N-Panel Controls** — Easy lighting and background switching
- **Camera Lock** — Navigate in camera view to reframe your shot
- **GPU Auto-Detection** — Automatically enables GPU rendering if available

---

## Installation

1. Download `blenderite_addon.zip`
2. Open Blender
3. Go to **Edit → Preferences → Add-ons**
4. Click **Install...** and select the zip file
5. Enable the addon by checking the box next to "Blenderite"

---

## Quick Start

1. Press **N** to open the sidebar, find the **Blenderite** tab
2. Click **S**, **M**, or **L** to create a studio (Small/Medium/Large)
3. **File → Import** your CAD model
4. Open the **Asset Browser** (Editor Type menu, bottom-left corner)
5. Drag materials from the Asset Browser onto your model
6. Press **Numpad 0** to see camera view (navigate to reframe)
7. Adjust **Lighting** and **Background** as needed
8. Press **F12** to render!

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
- Rough (Black, White, Gray)
- Satin (Black, White, Red, Blue, Green, Orange)
- Glossy (Black, White)
- Clear, Frosted, Smoked

### Metals
- Aluminium (Satin, Polished)
- Anodised (Black, Red, Blue, Gold)
- Steel (Polished, Satin)
- Chrome, Copper, Brass, Gold
- Brushed Stainless (procedural)

### Rubber & Elastomers
- Soft (Black, Gray)
- TPU (Black, White)
- Grip Textured, Silicone

### Special Materials
- Wood (Walnut, Oak — procedural with grain)
- Fabric (Woven Gray, Canvas Natural — procedural weave)
- Ceramic (Gloss, Matte)
- Glass (Clear, Frosted)
- Marble (procedural)
- Speaker Grill (perforated metal)
- Hex Mesh Grill (honeycomb pattern)

---

## Panel Controls

### Setup
- **S / M / L** — Create complete studio with materials (Small/Medium/Large template)
- **Studio Only** — Create just the lighting and camera
- **Materials Only** — Create just the material library

### Lighting
- **Left** — Key light from left (default product photography)
- **Right** — Key light from right
- **Both** — Two-sided lighting

### Background
- **White** — Solid white ground plane
- **Transparent** — Shadow catcher for compositing

### Render
- **Render (F12)** — Start rendering

---

## Tips

- **Reference_Suzanne** is a preview object — delete it when done
- Materials use **Object** coordinates — they work without UV unwrapping
- For transparent backgrounds, use **Transparent** mode and render to PNG
- The camera is locked to view — navigate in camera view to reframe your shot

---

## Requirements

- Blender 3.6 or newer
- Works with Blender 4.x

---

## Contributing

Contributions are welcome! Feel free to:

- Report bugs via Issues
- Suggest new materials or features
- Submit Pull Requests

### Adding New Materials

Materials are defined in `core/materials.py`. Use the helper functions:

```python
# Simple material
simple_material("Material_Name", (R, G, B, 1), roughness, metallic=0.0, transmission=0.0)

# Procedural material (see existing examples for node setup)
mat = get_or_create_material("Material_Name")
nodes = mat.node_tree.nodes
links = mat.node_tree.links
# ... set up nodes ...
mark_asset(mat)
```

---

## License

This project is licensed under the **GNU General Public License v3.0** — see the [LICENSE](LICENSE) file for details.

Blender addons must be GPL-compatible to be distributed.

---

## Credits

Created by **Dr B** for undergraduate industrial design students.

Built with assistance from Claude (Anthropic).

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.
