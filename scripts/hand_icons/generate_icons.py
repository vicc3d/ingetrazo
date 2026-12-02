#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Victor Crespo.
"""
Icon Generator for IngeTrazo (CAD 3D Environment)
Generates 24px and 16px SVG icons conforming strictly to:
- Inkscape template structure (template-layer + icon)
- 24px: stroke 1.5, dot 3 (r=1.5), bounds 2-22, isometric 30°
- 16px: stroke 1.0, dot 2 (r=1.0), bounds 1-15, diagonals 2:1
- Two colors: #000000 and #FF0000
- Semantic rules: geometric results, cursor clicks, active faces, dashed for previous/hidden.
"""

import os
from pathlib import Path

# Output goes to build/hand_icons/base/ (git-ignored), never into the repo.
BASE_DIR = Path(__file__).resolve().parents[2] / "build" / "hand_icons" / "base"
DIR_24 = BASE_DIR / "24px"
DIR_16 = BASE_DIR / "16px"

TEMPLATE_24 = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!-- 24 px template for an IngeTrazo icon: {name} -->
<svg
   width="24px"
   height="24px"
   viewBox="0 0 24 24"
   version="1.1"
   id="svg-{name}-24"
   sodipodi:docname="{name}.svg"
   xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
   xmlns="http://www.w3.org/2000/svg"
   xmlns:svg="http://www.w3.org/2000/svg">
  <defs id="defs1" />
  <sodipodi:namedview
     id="view"
     pagecolor="#ffffff"
     bordercolor="#888888"
     borderopacity="1"
     inkscape:pageopacity="0"
     inkscape:pagecheckerboard="false"
     inkscape:deskcolor="#d9d9d6"
     inkscape:document-units="px"
     showgrid="true"
     inkscape:zoom="22"
     inkscape:cx="12"
     inkscape:cy="12"
     inkscape:current-layer="icon"
     inkscape:snap-global="true"
     inkscape:snap-grids="true"
     inkscape:snap-to-guides="true"
     inkscape:showpageshadow="0">
    <inkscape:grid
       id="pixel-grid"
       type="xygrid"
       units="px"
       originx="0"
       originy="0"
       spacingx="1"
       spacingy="1"
       empspacing="4"
       color="#3f7fbf"
       opacity="0.15"
       empcolor="#3f7fbf"
       empopacity="0.3"
       visible="false"
       enabled="false" />
    <inkscape:grid
       type="axonomgrid"
       id="grid12"
       units="px"
       originx="12"
       originy="12"
       spacingx="3.7795276"
       spacingy="2"
       empcolor="#0099e5"
       empopacity="0.30196078"
       color="#0099e5"
       opacity="0.14901961"
       empspacing="5"
       dotted="false"
       gridanglex="30"
       gridanglez="30"
       enabled="true"
       visible="true" />
    <inkscape:page x="0" y="0" width="24" height="24" id="icon-page" inkscape:label="icon" margin="0" bleed="0" />
  </sodipodi:namedview>
  <g id="template-layer" inkscape:groupmode="layer" inkscape:label="template" sodipodi:insensitive="true">
    <rect x="2" y="2" width="20" height="20" style="fill:none;stroke:#e05a9a;stroke-width:0.06" id="bounds" />
    <path d="M12,0V24M0,12H24" style="fill:none;stroke:#e05a9a;stroke-width:0.06" id="axes" />
    <circle cx="12" cy="12" r="10" style="fill:none;stroke:#2f9be0;stroke-width:0.06" id="circle" />
    <rect x="3" y="3" width="18" height="18" style="fill:none;stroke:#2f9be0;stroke-width:0.06" id="live-area" />
  </g>
  <g id="icon" inkscape:groupmode="layer" inkscape:label="icon">
{content}
  </g>
</svg>
"""

TEMPLATE_16 = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!-- 16 px template for an IngeTrazo icon: {name} -->
<svg
   width="16px"
   height="16px"
   viewBox="0 0 16 16"
   version="1.1"
   id="svg-{name}-16"
   sodipodi:docname="{name}.svg"
   xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
   xmlns="http://www.w3.org/2000/svg"
   xmlns:svg="http://www.w3.org/2000/svg">
  <defs id="defs1" />
  <sodipodi:namedview
     id="view"
     pagecolor="#ffffff"
     bordercolor="#888888"
     borderopacity="1"
     inkscape:pageopacity="0"
     inkscape:pagecheckerboard="false"
     inkscape:deskcolor="#d9d9d6"
     inkscape:document-units="px"
     showgrid="true"
     inkscape:zoom="32"
     inkscape:cx="8"
     inkscape:cy="8"
     inkscape:current-layer="icon"
     inkscape:snap-global="true"
     inkscape:snap-grids="true"
     inkscape:snap-to-guides="true"
     inkscape:showpageshadow="0">
    <inkscape:grid
       id="pixel-grid"
       type="xygrid"
       units="px"
       originx="0"
       originy="0"
       spacingx="1"
       spacingy="1"
       empspacing="8"
       color="#3f7fbf"
       opacity="0.15"
       empcolor="#3f7fbf"
       empopacity="0.3"
       visible="true"
       enabled="true" />
    <inkscape:grid
       id="iso-grid"
       type="axonomgrid"
       units="px"
       originx="8"
       originy="8"
       spacingx="1"
       spacingy="2"
       dotted="false"
       gridanglex="26.565"
       gridanglez="26.565"
       empspacing="4"
       color="#e8833a"
       opacity="0.25"
       empcolor="#e8833a"
       empopacity="0.4"
       visible="true"
       enabled="true" />
    <inkscape:page x="0" y="0" width="16" height="16" id="icon-page" inkscape:label="icon" margin="0" bleed="0" />
  </sodipodi:namedview>
  <g id="template-layer" inkscape:groupmode="layer" inkscape:label="template" sodipodi:insensitive="true">
    <rect x="1" y="1" width="14" height="14" style="fill:none;stroke:#e05a9a;stroke-width:0.06" id="bounds" />
    <path d="M8,0V16M0,8H16" style="fill:none;stroke:#e05a9a;stroke-width:0.06" id="axes" />
    <circle cx="8" cy="8" r="7" style="fill:none;stroke:#2f9be0;stroke-width:0.06" id="circle" />
    <rect x="2" y="2" width="12" height="12" style="fill:none;stroke:#2f9be0;stroke-width:0.06" id="live-area" />
    <g id="guide-badge">
      <rect x="2" y="2" width="9" height="9" style="fill:none;stroke:#2fa84f;stroke-width:0.08;stroke-dasharray:0.4,0.3" id="guide-shape" />
      <path d="M10.5,12.5H14M12.5,10.5V14" style="fill:none;stroke:#2fa84f;stroke-width:0.08" id="guide-sign" />
      <circle cx="12.5" cy="12.5" r="0.25" style="fill:#2fa84f" id="guide-centre" />
    </g>
  </g>
  <g id="icon" inkscape:groupmode="layer" inkscape:label="icon">
{content}
  </g>
</svg>
"""

# Complete Master Catalog
ICONS = [
    # ==========================================
    # 1. TOOLS: MAIN AND EDITING
    # ==========================================
    {
        "name": "select",
        "category": "Main and Editing",
        "desc": "Technical arrow with a red selection dot on the active vertex",
        "svg24": """    <path d="M 4 3 L 4 17.5 L 8.5 13.5 L 12.5 21 L 14.8 19.8 L 10.8 12.5 L 16.5 12.5 Z" fill="#000000" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="4" cy="3" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 3 2 L 3 12 L 6 9.2 L 9 14.5 L 10.6 13.6 L 7.6 8.5 L 11.5 8.5 Z" fill="#000000" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="3" cy="2" r="1" fill="#FF0000" />"""
    },
    {
        "name": "search",
        "category": "Main and Editing",
        "desc": "Command line field: «›» with a red insertion cursor",
        "svg24": """    <path d="M 5 6 L 11 12 L 5 18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="15" y1="6" x2="15" y2="18" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <path d="M 3.5 4 L 7.5 8 L 3.5 12" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="11" y1="4" x2="11" y2="12" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "save",
        "category": "Main and Editing",
        "desc": "Technical sheet with a folded corner and a red vector going down to a file line",
        "svg24": """    <path d="M 5 18 L 5 4 L 14 4 L 19 9 L 19 18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 14 4 L 14 9 L 19 9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="3" y1="21" x2="21" y2="21" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 12 7 L 12 15 M 9.5 12.5 L 12 15 L 14.5 12.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 3 12 L 3 3 L 9.5 3 L 13 6.5 L 13 12" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 9.5 3 L 9.5 6.5 L 13 6.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="2" y1="14.5" x2="14" y2="14.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 8 5 L 8 11 M 6 9 L 8 11 L 10 9" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "undo",
        "category": "Main and Editing",
        "desc": "Previous edge dashed and a short red vector going back to it",
        "svg24": """    <line x1="4" y1="6" x2="4" y2="18" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <path d="M 20 12 L 8 12 M 11.5 8.5 L 8 12 L 11.5 15.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="3" y1="4" x2="3" y2="12" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <path d="M 13 8 L 6 8 M 8.5 5.5 L 6 8 L 8.5 10.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "redo",
        "category": "Main and Editing",
        "desc": "Mirror of undo: vector moving forward to the projected red edge",
        "svg24": """    <line x1="20" y1="6" x2="20" y2="18" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <path d="M 4 12 L 16 12 M 12.5 8.5 L 16 12 L 12.5 15.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="13" y1="4" x2="13" y2="12" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <path d="M 3 8 L 10 8 M 7.5 5.5 L 10 8 L 7.5 10.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "eraser",
        "category": "Main and Editing",
        "desc": "Split edge: one solid stretch and one dashed, with a red click at the cut",
        "svg24": """    <line x1="4" y1="19" x2="11" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="13" y1="10" x2="20" y2="3" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="11" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="3" y1="13" x2="7" y2="9" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="9" y1="7" x2="13" y2="3" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "paint",
        "category": "Main and Editing",
        "desc": "Receiving isometric face filled in red, with structural edges",
        "svg24": """    <polygon points="12,4 20,8.6 12,13.2 4,8.6" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4 8.6 L 4 15.4 L 12 20 L 20 15.4 L 20 8.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="12" y1="13.2" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5 L 13.5 10.5 L 13.5 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="8" y1="8.5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "eyedropper",
        "category": "Main and Editing",
        "desc": "Isometric face with a red sampling dot and a small vector rising from it",
        "svg24": """    <polygon points="12,11 20,15.6 12,20.2 4,15.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <circle cx="12" cy="15.6" r="1.5" fill="#FF0000" />
    <path d="M 12 15.6 L 12 4 M 9.5 6.5 L 12 4 L 14.5 6.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,8 13.5,11 8,14 2.5,11" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <circle cx="8" cy="11" r="1" fill="#FF0000" />
    <path d="M 8 11 L 8 3 M 6 5 L 8 3 L 10 5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },

    # ==========================================
    # 2. TOOLS: DRAWING
    # ==========================================
    {
        "name": "line",
        "category": "Drawing",
        "desc": "Line segment with two red click points",
        "svg24": """    <line x1="5" y1="19" x2="19" y2="5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="5" cy="19" r="1.5" fill="#FF0000" />
    <circle cx="19" cy="5" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="3" y1="13" x2="13" y2="3" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="3" cy="13" r="1" fill="#FF0000" />
    <circle cx="13" cy="3" r="1" fill="#FF0000" />"""
    },
    {
        "name": "freehand",
        "category": "Drawing",
        "desc": "Continuous wavy stroke with a red start node",
        "svg24": """    <path d="M 5 19 C 7 10, 10 7, 13 13 C 15 17, 18 16, 19 5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="5" cy="19" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 3 13 C 5 7, 7 5, 9 9 C 11 12, 12 11, 13 3" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="3" cy="13" r="1" fill="#FF0000" />"""
    },
    {
        "name": "rectangle",
        "category": "Drawing",
        "desc": "Rectangle with open corners and two clicks on opposite corners",
        "svg24": """    <path d="M 4 9 L 4 5 L 8 5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 16 5 L 20 5 L 20 9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 20 15 L 20 19 L 16 19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 8 19 L 4 19 L 4 15" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="5.5" y1="6.5" x2="18.5" y2="17.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.5, 2.25" opacity="0.6" />
    <circle cx="4" cy="5" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="19" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 3 6 L 3 3 L 6 3" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 10 3 L 13 3 L 13 6" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 13 10 L 13 13 L 10 13" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 6 13 L 3 13 L 3 10" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="4" y1="4" x2="12" y2="12" stroke="#000000" stroke-width="0.75" stroke-linecap="round" stroke-dasharray="1, 1.5" opacity="0.6" />
    <circle cx="3" cy="3" r="1" fill="#FF0000" />
    <circle cx="13" cy="13" r="1" fill="#FF0000" />"""
    },
    {
        "name": "rectangle_center",
        "category": "Drawing",
        "desc": "Rectangle from the centre: first click in the centre, second in a red corner",
        "svg24": """    <rect x="4" y="5" width="16" height="14" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="12" y1="12" x2="20" y2="5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="5" r="1.5" fill="#FF0000" />""",
        "svg16": """    <rect x="2.5" y="3.5" width="11" height="9" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="8" y1="8" x2="13.5" y2="3.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />
    <circle cx="13.5" cy="3.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "rotated_rect",
        "category": "Drawing",
        "desc": "Rotated rectangle with 3 parametric clicks (origin, base and height)",
        "svg24": """    <polygon points="5,17 17,20 19,10 7,7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <circle cx="5" cy="17" r="1.5" fill="#FF0000" />
    <circle cx="17" cy="20" r="1.5" fill="#FF0000" />
    <circle cx="19" cy="10" r="1.5" fill="#FF0000" />""",
        "svg16": """    <polygon points="3,12 11,14 13,7 5,5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <circle cx="3" cy="12" r="1" fill="#FF0000" />
    <circle cx="11" cy="14" r="1" fill="#FF0000" />
    <circle cx="13" cy="7" r="1" fill="#FF0000" />"""
    },
    {
        "name": "circle",
        "category": "Drawing",
        "desc": "Circle with a red centre and a dashed radius",
        "svg24": """    <circle cx="12" cy="12" r="8.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="12" y1="12" x2="20.5" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <circle cx="8" cy="8" r="5.5" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="8" y1="8" x2="13.5" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "polygon",
        "category": "Drawing",
        "desc": "Hexagon with a red centre and a construction radius to a vertex",
        "svg24": """    <polygon points="12,3.5 19.5,7.8 19.5,16.2 12,20.5 4.5,16.2 4.5,7.8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="12" y1="12" x2="19.5" y2="7.8" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <polygon points="8,2.5 13,5.4 13,10.6 8,13.5 3,10.6 3,5.4" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="8" y1="8" x2="13" y2="5.4" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "arc",
        "category": "Drawing",
        "desc": "2-point arc with red ends and a dashed chord",
        "svg24": """    <path d="M 4 18 A 11 11 0 0 1 20 18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="4" y1="18" x2="20" y2="18" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="4" cy="18" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="18" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 2.5 12.5 A 7 7 0 0 1 13.5 12.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="2.5" y1="12.5" x2="13.5" y2="12.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="2.5" cy="12.5" r="1" fill="#FF0000" />
    <circle cx="13.5" cy="12.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "arc3",
        "category": "Drawing",
        "desc": "3-point arc with the 3 nodes in red",
        "svg24": """    <path d="M 4 18 Q 12 4 20 14" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="4" cy="18" r="1.5" fill="#FF0000" />
    <circle cx="10" cy="8.5" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="14" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 2.5 13 Q 8 3 13.5 10" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="2.5" cy="13" r="1" fill="#FF0000" />
    <circle cx="6.5" cy="6.5" r="1" fill="#FF0000" />
    <circle cx="13.5" cy="10" r="1" fill="#FF0000" />"""
    },
    {
        "name": "center_arc",
        "category": "Drawing",
        "desc": "Arc by centre with a red centre node and two dashed radii",
        "svg24": """    <path d="M 5 6 A 13 13 0 0 1 18 19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5" y1="19" x2="5" y2="6" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <line x1="5" y1="19" x2="18" y2="19" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="5" cy="19" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 3.5 4 A 9 9 0 0 1 12.5 13" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3.5" y1="13" x2="3.5" y2="4" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <line x1="3.5" y1="13" x2="12.5" y2="13" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="3.5" cy="13" r="1" fill="#FF0000" />"""
    },
    {
        "name": "pie",
        "category": "Drawing",
        "desc": "Closed circular sector with a red centre",
        "svg24": """    <path d="M 6 18 L 6 6 A 12 12 0 0 1 18 18 Z" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <circle cx="6" cy="18" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 4 13 L 4 4.5 A 8.5 8.5 0 0 1 12.5 13 Z" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <circle cx="4" cy="13" r="1" fill="#FF0000" />"""
    },

    # ==========================================
    # 3. TOOLS: 3D MODIFY
    # ==========================================
    {
        "name": "pushpull",
        "category": "3D Modify",
        "desc": "Red active face on a dashed volume",
        "svg24": """    <path d="M 4 13.5 L 4 17.5 L 12 21 L 20 17.5 L 20 13.5 M 12 21 L 12 11" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <polygon points="12,3.5 20,7.5 12,11.5 4,7.5" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="4" y1="7.5" x2="4" y2="13.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="20" y1="7.5" x2="20" y2="13.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <path d="M 2.5 8.5 L 2.5 11.5 L 8 14 L 13.5 11.5 L 13.5 8.5 M 8 14 L 8 6.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <polygon points="8,2.5 13.5,5 8,7.5 2.5,5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="2.5" y1="5" x2="2.5" y2="8.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="13.5" y1="5" x2="13.5" y2="8.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "move",
        "category": "3D Modify",
        "desc": "Original shape dashed, moved shape solid and a red vector",
        "svg24": """    <rect x="3.5" y="11.5" width="8" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <rect x="12.5" y="4.5" width="8" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <path d="M 7.5 15.5 L 16.5 8.5 M 13 8.5 L 16.5 8.5 L 16.5 12" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="7.5" width="5.5" height="5.5" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <rect x="8" y="3" width="5.5" height="5.5" fill="none" stroke="#000000" stroke-width="1" />
    <path d="M 5.2 10.2 L 10.8 5.8 M 8.5 5.8 L 10.8 5.8 L 10.8 8.1" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "rotate",
        "category": "3D Modify",
        "desc": "Shape before dashed, rotated shape solid, red centre and arrow",
        "svg24": """    <rect x="7" y="7" width="10" height="10" transform="rotate(30 12 12)" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="7" y="7" width="10" height="10" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />
    <path d="M 18 7.5 A 8.5 8.5 0 0 1 20 13 M 18.5 14 L 20 13 L 20.5 11" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="4.5" y="4.5" width="7" height="7" transform="rotate(30 8 8)" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="4.5" y="4.5" width="7" height="7" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />
    <path d="M 12.5 5 A 6 6 0 0 1 14 9 M 12.5 9.5 L 14 9 L 14.5 7.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "scale",
        "category": "3D Modify",
        "desc": "Small square dashed and larger square solid; red fixed corner",
        "svg24": """    <rect x="5" y="5" width="14" height="14" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <rect x="5" y="12" width="7" height="7" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <circle cx="5" cy="19" r="1.5" fill="#FF0000" />""",
        "svg16": """    <rect x="3" y="3" width="10" height="10" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <rect x="3" y="8" width="5" height="5" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <circle cx="3" cy="13" r="1" fill="#FF0000" />"""
    },
    {
        "name": "flip",
        "category": "3D Modify",
        "desc": "Asymmetric shape and its dashed reflection with a red mirror axis",
        "svg24": """    <line x1="12" y1="3" x2="12" y2="21" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <polygon points="10,6 4,12 10,18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="14,6 20,12 14,18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <line x1="8" y1="2" x2="8" y2="14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <polygon points="6.5,4 2.5,8 6.5,12" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="9.5,4 13.5,8 9.5,12" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "followme",
        "category": "3D Modify",
        "desc": "Profile running along a red path, leaving an isometric tube",
        "svg24": """    <path d="M 5 19 C 5 11, 12 13, 19 6" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <ellipse cx="5" cy="19" rx="2" ry="3.5" fill="none" stroke="#000000" stroke-width="1.5" transform="rotate(-30 5 19)" />
    <ellipse cx="19" cy="6" rx="2" ry="3.5" fill="none" stroke="#000000" stroke-width="1.5" transform="rotate(-30 19 6)" />
    <path d="M 3.5 16 C 4 9, 11 10, 17.5 3.5 M 6.5 20.5 C 7 13.5, 14 15, 20 8.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <path d="M 3.5 12.5 C 3.5 7, 8 8.5, 12.5 3.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <ellipse cx="3.5" cy="12.5" rx="1.5" ry="2.2" fill="none" stroke="#000000" stroke-width="1" transform="rotate(-30 3.5 12.5)" />
    <ellipse cx="12.5" cy="3.5" rx="1.5" ry="2.2" fill="none" stroke="#000000" stroke-width="1" transform="rotate(-30 12.5 3.5)" />
    <path d="M 2.5 10.5 C 3 5.5, 7.5 6.5, 11.5 2 M 4.5 14.5 C 5 9.5, 9.5 10.5, 13.5 5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "offset",
        "category": "3D Modify",
        "desc": "Outer polygon and a red concentric parallel copy inside",
        "svg24": """    <rect x="4" y="4" width="16" height="16" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="8.5" y="8.5" width="7" height="7" rx="0.5" fill="none" stroke="#FF0000" stroke-width="1.5" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="11" height="11" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="5.5" y="5.5" width="5" height="5" fill="none" stroke="#FF0000" stroke-width="1" />"""
    },
    {
        "name": "fillet",
        "category": "3D Modify",
        "desc": "Sharp vertex dashed, tangent arc solid and a red radius",
        "svg24": """    <path d="M 4 20 L 4 12 A 8 8 0 0 1 12 4 L 20 4" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 4 12 L 4 4 L 12 4" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <line x1="12" y1="12" x2="6.5" y2="6.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 3 13 L 3 8 A 5 5 0 0 1 8 3 L 13 3" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 3 8 L 3 3 L 8 3" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <line x1="8" y1="8" x2="4.5" y2="4.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },

    # ==========================================
    # 4. TOOLS: ANNOTATION AND INSPECTION
    # ==========================================
    {
        "name": "tape",
        "category": "Annotation",
        "desc": "Measurement between two red reference points with a measure line",
        "svg24": """    <line x1="5.5" y1="12" x2="18.5" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="7" y1="9.5" x2="7" y2="14.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="12" y1="10.5" x2="12" y2="13.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="17" y1="9.5" x2="17" y2="14.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="4" cy="12" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="4" y1="8" x2="12" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="5.5" y1="6" x2="5.5" y2="10" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="8" y1="6.8" x2="8" y2="9.2" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="10.5" y1="6" x2="10.5" y2="10" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="3" cy="8" r="1" fill="#FF0000" />
    <circle cx="13" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "protractor",
        "category": "Annotation",
        "desc": "Two rays from a red vertex with a dashed angle arc",
        "svg24": """    <line x1="5" y1="19" x2="20" y2="19" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5" y1="19" x2="18" y2="6" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 14 19 A 9 9 0 0 0 11.4 12.6" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="5" cy="19" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="3" y1="13" x2="13" y2="13" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3" y1="13" x2="12" y2="4" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 9.5 13 A 6.5 6.5 0 0 0 7.6 8.4" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="3" cy="13" r="1" fill="#FF0000" />"""
    },
    {
        "name": "change_axes",
        "category": "Annotation",
        "desc": "Change axes: previous axis triad dashed and new isometric triad with a red origin",
        "svg24": """    <path d="M 8 10 L 8 3.5 M 8 10 L 3.5 12.6 M 8 10 L 13 12.9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <path d="M 13 15.5 L 13 5.5 M 13 15.5 L 20.5 19.8 M 13 15.5 L 5.5 19.8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="13" cy="15.5" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 5.5 6.8 L 5.5 2.2 M 5.5 6.8 L 2.2 8.5 M 5.5 6.8 L 9 8.6" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <path d="M 9 10.5 L 9 3.8 M 9 10.5 L 13.8 13.2 M 9 10.5 L 4.2 13.2" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="9" cy="10.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "dimension",
        "category": "Annotation",
        "desc": "Technical dimension with extension lines, dimension arrows and red points",
        "svg24": """    <line x1="4" y1="19" x2="20" y2="19" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="4" y1="19" x2="4" y2="8" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="20" y1="19" x2="20" y2="8" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 4 10 L 20 10 M 6.5 8 L 4 10 L 6.5 12 M 17.5 8 L 20 10 L 17.5 12" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="4" cy="19" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="19" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="3" y1="13" x2="13" y2="13" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3" y1="13" x2="3" y2="5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="13" y1="13" x2="13" y2="5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 3 7 L 13 7 M 5 5.5 L 3 7 L 5 8.5 M 11 5.5 L 13 7 L 11 8.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="3" cy="13" r="1" fill="#FF0000" />
    <circle cx="13" cy="13" r="1" fill="#FF0000" />"""
    },
    {
        "name": "text",
        "category": "Annotation",
        "desc": "Bent leader line from a red point to 3 lines of text",
        "svg24": """    <circle cx="4" cy="19" r="1.5" fill="#FF0000" />
    <path d="M 4 19 L 10 9 L 13 9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="15" y1="6" x2="20" y2="6" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="15" y1="9" x2="20" y2="9" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="15" y1="12" x2="18.5" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <circle cx="2.5" cy="13" r="1" fill="#FF0000" />
    <path d="M 2.5 13 L 7 6 L 9.5 6" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="11" y1="4" x2="14" y2="4" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="11" y1="6" x2="14" y2="6" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="11" y1="8" x2="13" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "geopath",
        "category": "Annotation",
        "desc": "Polyline over terrain with vertices; the first one in red",
        "svg24": """    <path d="M 4 17 L 9 9 L 15 14 L 20 6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="3" y1="20" x2="21" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" opacity="0.5" />
    <circle cx="4" cy="17" r="1.5" fill="#FF0000" />
    <circle cx="9" cy="9" r="1.5" fill="#000000" />
    <circle cx="15" cy="14" r="1.5" fill="#000000" />
    <circle cx="20" cy="6" r="1.5" fill="#000000" />""",
        "svg16": """    <path d="M 3 12 L 6.5 6.5 L 10.5 10 L 13.5 4" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="2" y1="14" x2="14" y2="14" stroke="#000000" stroke-width="0.75" stroke-linecap="round" stroke-dasharray="1, 1.5" opacity="0.5" />
    <circle cx="3" cy="12" r="1" fill="#FF0000" />
    <circle cx="6.5" cy="6.5" r="1" fill="#000000" />
    <circle cx="10.5" cy="10" r="1" fill="#000000" />
    <circle cx="13.5" cy="4" r="1" fill="#000000" />"""
    },
    {
        "name": "text3d",
        "category": "Annotation",
        "desc": "Technical letter extruded in isometric with a red front face",
        "svg24": """    <polygon points="5,7 13,7 13,10 9,10 9,13 12,13 12,16 9,16 9,21 5,21" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 13 7 L 18 3.5 L 18 6.5 L 13 10 M 18 3.5 L 10 3.5 L 5 7 M 12 13 L 17 9.5 L 17 12.5 L 12 16 M 9 21 L 14 17.5 L 14 14.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="3.5,5 9,5 9,7 6.5,7 6.5,9 8.5,9 8.5,11 6.5,11 6.5,14 3.5,14" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 9 5 L 12.5 2.5 L 12.5 4.5 L 9 7 M 12.5 2.5 L 7 2.5 L 3.5 5 M 8.5 9 L 12 6.5 L 12 8.5 L 8.5 11 M 6.5 14 L 10 11.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },

    # ==========================================
    # 5. SECTIONS
    # ==========================================
    {
        "name": "section",
        "category": "Sections",
        "desc": "Isometric volume cut with a red cut face",
        "svg24": """    <polygon points="12,3.5 20,8.1 12,12.7 4,8.1" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,12.7 20,8.1 20,15.4 12,20" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4 8.1 L 4 15.4 L 12 20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,8.5 13.5,5.5 13.5,10.5 8,13.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "section_planes",
        "category": "Sections",
        "desc": "Isolated section plane, dashed",
        "svg24": """    <polygon points="12,4 21,9 12,14 3,9" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" stroke-linejoin="round" />
    <line x1="12" y1="4" x2="12" y2="20" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <polygon points="8,3 14,6.5 8,10 2,6.5" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" stroke-linejoin="round" />
    <line x1="8" y1="3" x2="8" y2="13.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "section_cuts",
        "category": "Sections",
        "desc": "Volume cut in a step without showing the plane",
        "svg24": """    <polygon points="12,4 20,8.6 20,15.4 12,20 4,15.4 4,8.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 12 4 L 12 12 L 20 8.6 M 12 12 L 4 8.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,12 16,10.3 16,15.5 12,17.2" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 13.5,10.5 8,13.5 2.5,10.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 8 2.5 L 8 8 L 13.5 5.5 M 8 8 L 2.5 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,8 11,6.5 11,10.5 8,11.8" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "section_fill",
        "category": "Sections",
        "desc": "Cut face with red section hatching",
        "svg24": """    <polygon points="12,4 20,8.6 12,13.2 4,8.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,13.2 20,8.6 20,15.4 12,20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4 8.6 L 4 15.4 L 12 20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="14" y1="11" x2="18" y2="15" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="12" y1="15" x2="16" y2="19" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,8.5 13.5,5.5 13.5,10.5 8,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="9.5" y1="7" x2="12.5" y2="10" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <line x1="8" y1="10" x2="10.5" y2="12.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },

    # ==========================================
    # 6. SOLIDS: BOOLEAN OPERATIONS
    # ==========================================
    {
        "name": "outer_shell",
        "category": "Solids",
        "desc": "Two overlapping volumes: only the outline solid, the inside dotted",
        "svg24": """    <path d="M 4 6 L 14 6 L 14 10 L 20 10 L 20 20 L 10 20 L 10 16 L 4 16 Z" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 14 10 L 10 10 L 10 16" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 3" />""",
        "svg16": """    <path d="M 2.5 4.5 L 9.5 4.5 L 9.5 7.5 L 13.5 7.5 L 13.5 13.5 L 6.5 13.5 L 6.5 11.5 L 2.5 11.5 Z" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 9.5 7.5 L 6.5 7.5 L 6.5 11.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 2" />"""
    },
    {
        "name": "solid_union",
        "category": "Solids",
        "desc": "Union of two volumes: merged outline solid and inner division dotted",
        "svg24": """    <path d="M 4 4 L 14 4 L 14 10 L 20 10 L 20 20 L 10 20 L 10 14 L 4 14 Z" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 14 10 L 10 10 L 10 14" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 3" />""",
        "svg16": """    <path d="M 2.5 2.5 L 9.5 2.5 L 9.5 6.5 L 13.5 6.5 L 13.5 13.5 L 6.5 13.5 L 6.5 9.5 L 2.5 9.5 Z" fill="none" stroke="#FF0000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 9.5 6.5 L 6.5 6.5 L 6.5 9.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 2" />"""
    },
    {
        "name": "solid_subtract",
        "category": "Solids",
        "desc": "Base volume with the subtracted imprint dotted",
        "svg24": """    <polygon points="4,6 13,6 13,11 19,11 19,19 4,19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 13 6 L 19 6 L 19 11" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 3" />""",
        "svg16": """    <polygon points="2.5,4.5 9.5,4.5 9.5,8.5 13.5,8.5 13.5,13.5 2.5,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 9.5 4.5 L 13.5 4.5 L 13.5 8.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 2" />"""
    },
    {
        "name": "solid_trim",
        "category": "Solids",
        "desc": "The first volume trims the second: trimmed volume with a red sharp edge and the cutter dotted",
        "svg24": """    <rect x="4" y="4" width="9" height="9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 3" />
    <polygon points="8.5,8.5 19.5,8.5 19.5,19.5 8.5,19.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 8.5 13 L 13 13 L 13 8.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="6" height="6" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 2" />
    <polygon points="5.5,5.5 13.5,5.5 13.5,13.5 5.5,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 5.5 8.5 L 8.5 8.5 L 8.5 5.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "solid_intersect",
        "category": "Solids",
        "desc": "Boolean intersection: shared volume in red and base volumes dotted",
        "svg24": """    <path d="M 15 9 L 15 4 L 4 4 L 4 15 L 9 15" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 3" />
    <path d="M 15 20 L 20 20 L 20 9 L 9 9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 3" />
    <rect x="9" y="9" width="6" height="6" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 10.5 6.5 L 10.5 2.5 L 2.5 2.5 L 2.5 10.5 L 6.5 10.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 2" />
    <path d="M 10.5 13.5 L 13.5 13.5 L 13.5 6.5 L 6.5 6.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0, 2" />
    <rect x="6.5" y="6.5" width="4" height="4" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "solid_split",
        "category": "Solids",
        "desc": "Two volumes split by the red cut line",
        "svg24": """    <polygon points="4,5 11,5 8,19 4,19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="14,5 20,5 20,19 11,19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="12.5" y1="3" x2="9.5" y2="21" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="2.5,3.5 7.5,3.5 5.5,13 2.5,13" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="9.5,3.5 13.5,3.5 13.5,13 7.5,13" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="8.5" y1="2" x2="6.5" y2="14.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },

    # ==========================================
    # 7. NAVIGATION AND CAMERA
    # ==========================================
    {
        "name": "position_camera",
        "category": "Navigation",
        "desc": "Eye (red dot) with its height above the ground plane",
        "svg24": """    <line x1="4" y1="20" x2="20" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="12" y1="7" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="6" r="1.5" fill="#FF0000" />
    <path d="M 8 6 C 9.5 4, 14.5 4, 16 6 C 14.5 8, 9.5 8, 8 6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <line x1="2.5" y1="13.5" x2="13.5" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="8" y1="5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="4" r="1" fill="#FF0000" />
    <path d="M 5 4 C 6 2.5, 10 2.5, 11 4 C 10 5.5, 6 5.5, 5 4" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "walk",
        "category": "Navigation",
        "desc": "Footsteps on a ground line; the last one in red",
        "svg24": """    <line x1="3" y1="20" x2="21" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <ellipse cx="6" cy="14" rx="2" ry="3.5" fill="none" stroke="#000000" stroke-width="1.5" transform="rotate(15 6 14)" />
    <ellipse cx="12" cy="10" rx="2" ry="3.5" fill="none" stroke="#000000" stroke-width="1.5" transform="rotate(-15 12 10)" />
    <ellipse cx="18" cy="6" rx="2" ry="3.5" fill="#FF0000" stroke="#000000" stroke-width="1.5" transform="rotate(15 18 6)" />""",
        "svg16": """    <line x1="2" y1="14" x2="14" y2="14" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <ellipse cx="4" cy="10" rx="1.3" ry="2.2" fill="none" stroke="#000000" stroke-width="1" transform="rotate(15 4 10)" />
    <ellipse cx="8" cy="7" rx="1.3" ry="2.2" fill="none" stroke="#000000" stroke-width="1" transform="rotate(-15 8 7)" />
    <ellipse cx="12" cy="4" rx="1.3" ry="2.2" fill="#FF0000" stroke="#000000" stroke-width="1" transform="rotate(15 12 4)" />"""
    },
    {
        "name": "look_around",
        "category": "Navigation",
        "desc": "Eye (red dot) and a turning view cone",
        "svg24": """    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />
    <path d="M 12 12 L 6 5 M 12 12 L 18 5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 7 5 A 8 8 0 0 1 17 5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <path d="M 19 13 A 7 7 0 1 1 13 19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 16 19 L 13 19 L 13 16" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <circle cx="8" cy="8" r="1" fill="#FF0000" />
    <path d="M 8 8 L 4 3 M 8 8 L 12 3" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 4.5 3.5 A 5 5 0 0 1 11.5 3.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <path d="M 13 9 A 5 5 0 1 1 9 13" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 11 13 L 9 13 L 9 11" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "first_person",
        "category": "Navigation",
        "desc": "View cone in perspective from below, with no human figure",
        "svg24": """    <line x1="3" y1="21" x2="12" y2="5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="21" y1="21" x2="12" y2="5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="6" y1="16" x2="18" y2="16" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="5" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="2" y1="14.5" x2="8" y2="3.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="14" y1="14.5" x2="8" y2="3.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="4" y1="11" x2="12" y2="11" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="3.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "orbit",
        "category": "Navigation",
        "desc": "Elliptical orbit around a central volume with a red direction of turn",
        "svg24": """    <polygon points="12,7 16,9.5 12,12 8,9.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 8 9.5 L 8 14.5 L 12 17 L 16 14.5 L 16 9.5 M 12 12 L 12 17" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 3.5 13 C 3.5 8, 20.5 8, 20.5 13 C 20.5 17, 6 17.5 4 14.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 6.5 17 L 4 14.5 L 4.5 18" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,4.5 11,6.2 8,8 5,6.2" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 5 6.2 L 5 9.8 L 8 11.5 L 11 9.8 L 11 6.2 M 8 8 L 8 11.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 2.5 9 C 2.5 5.5, 13.5 5.5, 13.5 9 C 13.5 12, 4 12.5 2.8 10.2" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <path d="M 4.5 11.8 L 2.8 10.2 L 3.2 12.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "pan",
        "category": "Navigation",
        "desc": "Panned viewport frame, previous frame dashed and a red vector",
        "svg24": """    <rect x="3.5" y="3.5" width="13" height="13" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <rect x="7.5" y="7.5" width="13" height="13" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <path d="M 8 8 L 15 15 M 11.5 15 L 15 15 L 15 11.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="9" height="9" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <rect x="5" y="5" width="9" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <path d="M 5.5 5.5 L 10 10 M 7.5 10 L 10 10 L 10 7.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "zoom",
        "category": "Navigation",
        "desc": "Two proportional concentric frames, the inner one in red",
        "svg24": """    <rect x="3.5" y="3.5" width="17" height="17" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="8" y="8" width="8" height="8" rx="0.5" fill="none" stroke="#FF0000" stroke-width="1.5" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="11" height="11" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="5.5" y="5.5" width="5" height="5" fill="none" stroke="#FF0000" stroke-width="1" />"""
    },
    {
        "name": "zoom_window",
        "category": "Navigation",
        "desc": "Dashed selection rectangle that becomes the framing",
        "svg24": """    <rect x="4" y="4" width="16" height="16" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <circle cx="4" cy="4" r="1.5" fill="#FF0000" />
    <circle cx="20" cy="20" r="1.5" fill="#FF0000" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="11" height="11" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <circle cx="2.5" cy="2.5" r="1" fill="#FF0000" />
    <circle cx="13.5" cy="13.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "zoom_extents",
        "category": "Navigation",
        "desc": "Geometric model with 4 viewport corners fitted to it",
        "svg24": """    <polygon points="12,7 16,9.5 12,12 8,9.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 8 9.5 L 8 14.5 L 12 17 L 16 14.5 L 16 9.5 M 12 12 L 12 17" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 3.5 7 L 3.5 3.5 L 7 3.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 17 3.5 L 20.5 3.5 L 20.5 7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 20.5 17 L 20.5 20.5 L 17 20.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 7 20.5 L 3.5 20.5 L 3.5 17" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,4.5 11,6.2 8,8 5,6.2" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 5 6.2 L 5 9.8 L 8 11.5 L 11 9.8 L 11 6.2 M 8 8 L 8 11.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 2.5 5 L 2.5 2.5 L 5 2.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 11 2.5 L 13.5 2.5 L 13.5 5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 13.5 11 L 13.5 13.5 L 11 13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 5 13.5 L 2.5 13.5 L 2.5 11" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "zoom_selection",
        "category": "Navigation",
        "desc": "Dashed selection with red framing marks",
        "svg24": """    <rect x="7" y="7" width="10" height="10" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <path d="M 4 8 L 4 4 L 8 4" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 16 4 L 20 4 L 20 8" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 20 16 L 20 20 L 16 20" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 8 20 L 4 20 L 4 16" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="5" y="5" width="6" height="6" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <path d="M 2.5 5.5 L 2.5 2.5 L 5.5 2.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 10.5 2.5 L 13.5 2.5 L 13.5 5.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 13.5 10.5 L 13.5 13.5 L 10.5 13.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 5.5 13.5 L 2.5 13.5 L 2.5 10.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },

    # ==========================================
    # 8. STANDARD VIEWS (CUBE FAMILY)
    # ==========================================
    {
        "name": "view_iso",
        "category": "Standard Views",
        "desc": "Isometric cube in wireframe/solid",
        "svg24": """    <polygon points="12,4 19.5,8.3 12,12.6 4.5,8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4.5 8.3 L 4.5 15.7 L 12 20 L 19.5 15.7 L 19.5 8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="12" y1="12.6" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5 L 13.5 10.5 L 13.5 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="8" y1="8.5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "view_top",
        "category": "Standard Views",
        "desc": "Isometric cube with a red top face",
        "svg24": """    <polygon points="12,4 19.5,8.3 12,12.6 4.5,8.3" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4.5 8.3 L 4.5 15.7 L 12 20 L 19.5 15.7 L 19.5 8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="12" y1="12.6" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5 L 13.5 10.5 L 13.5 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <line x1="8" y1="8.5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "view_front",
        "category": "Standard Views",
        "desc": "Isometric cube with a red left front face",
        "svg24": """    <polygon points="12,4 19.5,8.3 12,12.6 4.5,8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="4.5,8.3 12,12.6 12,20 4.5,15.7" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,12.6 19.5,8.3 19.5,15.7 12,20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="2.5,5.5 8,8.5 8,13.5 2.5,10.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,8.5 13.5,5.5 13.5,10.5 8,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "view_right",
        "category": "Standard Views",
        "desc": "Isometric cube with a red right side face",
        "svg24": """    <polygon points="12,4 19.5,8.3 12,12.6 4.5,8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="4.5,8.3 12,12.6 12,20 4.5,15.7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,12.6 19.5,8.3 19.5,15.7 12,20" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="2.5,5.5 8,8.5 8,13.5 2.5,10.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,8.5 13.5,5.5 13.5,10.5 8,13.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "view_bottom",
        "category": "Standard Views",
        "desc": "Isometric cube with a red bottom face",
        "svg24": """    <polygon points="12,11.4 19.5,15.7 12,20 4.5,15.7" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4.5 15.7 L 4.5 8.3 L 12 4 L 19.5 8.3 L 19.5 15.7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <line x1="12" y1="4" x2="12" y2="11.4" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <polygon points="8,7.5 13.5,10.5 8,13.5 2.5,10.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 10.5 L 2.5 5.5 L 8 2.5 L 13.5 5.5 L 13.5 10.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <line x1="8" y1="2.5" x2="8" y2="7.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "view_back",
        "category": "Standard Views",
        "desc": "Isometric cube with a red back face",
        "svg24": """    <polygon points="12,4 19.5,8.3 19.5,15.7 12,11.4" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 12 4 L 4.5 8.3 L 4.5 15.7 L 12 20 L 19.5 15.7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <line x1="12" y1="11.4" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 13.5,10.5 8,7.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 8 2.5 L 2.5 5.5 L 2.5 10.5 L 8 13.5 L 13.5 10.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <line x1="8" y1="7.5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "view_left",
        "category": "Standard Views",
        "desc": "Isometric cube with a red left back face",
        "svg24": """    <polygon points="12,4 4.5,8.3 4.5,15.7 12,11.4" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 12 4 L 19.5 8.3 L 19.5 15.7 L 12 20 L 4.5 15.7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <line x1="12" y1="11.4" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <polygon points="8,2.5 2.5,5.5 2.5,10.5 8,7.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 8 2.5 L 13.5 5.5 L 13.5 10.5 L 8 13.5 L 2.5 10.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <line x1="8" y1="7.5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />"""
    },

    # ==========================================
    # 9. BAR PANELS
    # ==========================================
    {
        "name": "styles",
        "category": "Bar Panels",
        "desc": "Cube: half with wireframe edges and half with a red shaded face",
        "svg24": """    <polygon points="12,4 19.5,8.3 12,12.6 4.5,8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,12.6 19.5,8.3 19.5,15.7 12,20" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4.5 8.3 L 4.5 15.7 L 12 20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,8.5 13.5,5.5 13.5,10.5 8,13.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "layers",
        "category": "Bar Panels",
        "desc": "Stacked layers in isometric: top one active in red, middle solid and bottom hidden",
        "svg24": """    <polygon points="12,3.5 20,7.5 12,11.5 4,7.5" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 4 12 L 12 16 L 20 12" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 4 16.5 L 12 20.5 L 20 16.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <polygon points="8,2.2 13.5,5 8,7.8 2.5,5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 2.5 7.8 L 8 10.6 L 13.5 7.8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 2.5 10.8 L 8 13.6 L 13.5 10.8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "shadows",
        "category": "Bar Panels",
        "desc": "Volume with a red shadow cast on the ground",
        "svg24": """    <polygon points="10,6 16,9.5 16,16 10,12.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="10,6 4,9.5 4,16 10,12.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="10,6 16,9.5 10,12.5 4,9.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="16,16 21,17 13,20 10,18" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <polygon points="7,4 11.5,6.5 11.5,11 7,8.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="7,4 2.5,6.5 2.5,11 7,8.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="7,4 11.5,6.5 7,8.5 2.5,6.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="11.5,11 14.5,12 9,14 7,12.5" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "dimension_style",
        "category": "Bar Panels",
        "desc": "Dimension style with the text 'd' and architectural ticks",
        "svg24": """    <line x1="4" y1="12" x2="20" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5" y1="8" x2="3" y2="16" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="21" y1="8" x2="19" y2="16" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="10" y="8" width="4" height="4" fill="#FF0000" />""",
        "svg16": """    <line x1="2.5" y1="8" x2="13.5" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3.5" y1="5.5" x2="1.5" y2="10.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="14.5" y1="5.5" x2="12.5" y2="10.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <rect x="6.5" y="5.5" width="3" height="3" fill="#FF0000" />"""
    },

    # ==========================================
    # 10. CONTEXT RADIAL
    # ==========================================
    {
        "name": "delete",
        "category": "Context Radial",
        "desc": "Shape with a dashed edge and a red cut/delete point",
        "svg24": """    <polygon points="4,5 12,5 12,19 4,19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 12 5 L 20 5 L 20 19 L 12 19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />
    <path d="M 10 10 L 14 14 M 14 10 L 10 14" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="2.5,3 8,3 8,13 2.5,13" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 8 3 L 13.5 3 L 13.5 13 L 8 13" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />
    <path d="M 6.8 6.8 L 9.2 9.2 M 9.2 6.8 L 6.8 9.2" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "group",
        "category": "Context Radial",
        "desc": "Two pieces grouped inside a red container box",
        "svg24": """    <rect x="3.5" y="3.5" width="17" height="17" rx="0.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <rect x="5.5" y="6" width="5.5" height="5.5" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <circle cx="14.5" cy="14.5" r="3" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <rect x="2" y="2" width="12" height="12" fill="none" stroke="#FF0000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <rect x="3.5" y="4" width="3.5" height="3.5" fill="none" stroke="#000000" stroke-width="1" />
    <circle cx="10.5" cy="10" r="2" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "hide",
        "category": "Context Radial",
        "desc": "Isometric box, fully dashed",
        "svg24": """    <polygon points="12,4 19.5,8.3 12,12.6 4.5,8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <path d="M 4.5 8.3 L 4.5 15.7 L 12 20 L 19.5 15.7 L 19.5 8.3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <line x1="12" y1="12.6" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <path d="M 2.5 5.5 L 2.5 10.5 L 8 13.5 L 13.5 10.5 L 13.5 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <line x1="8" y1="8.5" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "unhide",
        "category": "Context Radial",
        "desc": "Split isometric box: half dashed and half solid, visible",
        "svg24": """    <polygon points="12,4 4.5,8.3 4.5,15.7 12,20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <polygon points="12,4 19.5,8.3 19.5,15.7 12,20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="12" y1="4" x2="12" y2="20" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="8,2.5 2.5,5.5 2.5,10.5 8,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <polygon points="8,2.5 13.5,5.5 13.5,10.5 8,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="8" y1="2.5" x2="8" y2="13.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "intersect",
        "category": "Context Radial",
        "desc": "Two oblique planes crossing, with a red intersection edge",
        "svg24": """    <polygon points="4,6 18,6 15,16 3,16" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="8,3 21,3 16,19 5,19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="1.5, 2.25" />
    <line x1="8" y1="6" x2="15" y2="16" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="2.5,4 12,4 10,11 2,11" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="5.5,2 14,2 11,13 4,13" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" stroke-dasharray="1, 1.5" />
    <line x1="5.5" y1="4" x2="10" y2="11" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "reverse",
        "category": "Context Radial",
        "desc": "Face with the previous normal dashed and the new reversed normal in red",
        "svg24": """    <line x1="3" y1="12" x2="21" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="12" y1="12" x2="12" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <path d="M 12 12 L 12 4 M 9.5 6.5 L 12 4 L 14.5 6.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="2" y1="8" x2="14" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="8" y1="8" x2="8" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <path d="M 8 8 L 8 2.5 M 6 4.5 L 8 2.5 L 10 4.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "texture",
        "category": "Context Radial",
        "desc": "Isometric face with a texture grid and a red UV anchor point",
        "svg24": """    <polygon points="12,4 20,8.6 12,13.2 4,8.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <line x1="8" y1="6.3" x2="16" y2="10.9" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.5, 2.25" opacity="0.6" />
    <line x1="16" y1="6.3" x2="8" y2="10.9" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.5, 2.25" opacity="0.6" />
    <circle cx="4" cy="8.6" r="1.5" fill="#FF0000" />""",
        "svg16": """    <polygon points="8,2.5 13.5,5.5 8,8.5 2.5,5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <line x1="5.2" y1="4" x2="10.8" y2="7" stroke="#000000" stroke-width="0.75" stroke-linecap="round" stroke-dasharray="1, 1.5" opacity="0.6" />
    <line x1="10.8" y1="4" x2="5.2" y2="7" stroke="#000000" stroke-width="0.75" stroke-linecap="round" stroke-dasharray="1, 1.5" opacity="0.6" />
    <circle cx="2.5" cy="5.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "paste",
        "category": "Context Radial",
        "desc": "Object in place (solid) from a previous dashed copy",
        "svg24": """    <rect x="4" y="4" width="8" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <rect x="12" y="12" width="8" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <path d="M 8 12 L 16 12 M 13.5 9.5 L 16 12 L 13.5 14.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="5.5" height="5.5" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <rect x="8" y="8" width="5.5" height="5.5" fill="none" stroke="#000000" stroke-width="1" />
    <path d="M 5.5 8 L 10.5 8 M 9 6.5 L 10.5 8 L 9 9.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "explode",
        "category": "Context Radial",
        "desc": "Dashed group box with ungrouped pieces spreading out",
        "svg24": """    <rect x="3.5" y="3.5" width="17" height="17" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <rect x="5" y="5" width="4.5" height="4.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <circle cx="16.5" cy="7.5" r="2.2" fill="none" stroke="#000000" stroke-width="1.5" />
    <polygon points="12,15 15,20 9,20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 10 10 L 14 14 M 14 10 L 10 14" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2" y="2" width="12" height="12" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <rect x="3.5" y="3.5" width="3" height="3" fill="none" stroke="#000000" stroke-width="1" />
    <circle cx="11" cy="5" r="1.5" fill="none" stroke="#000000" stroke-width="1" />
    <polygon points="8,10 10,13.5 6,13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 7 7 L 9 9 M 9 7 L 7 9" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "component",
        "category": "Context Radial",
        "desc": "Component box with a red instance origin vertex",
        "svg24": """    <rect x="4" y="4" width="16" height="16" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="4" y1="12" x2="20" y2="12" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <line x1="12" y1="4" x2="12" y2="20" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <circle cx="4" cy="20" r="1.5" fill="#FF0000" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="11" height="11" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="2.5" y1="8" x2="13.5" y2="8" stroke="#000000" stroke-width="0.75" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <line x1="8" y1="2.5" x2="8" y2="13.5" stroke="#000000" stroke-width="0.75" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <circle cx="2.5" cy="13.5" r="1" fill="#FF0000" />"""
    },

    # ==========================================
    # 11. INTERFACE: PANELS AND CHROME
    # ==========================================
    {
        "name": "add",
        "category": "Panels",
        "desc": "Orthogonal «+» sign, centred and balanced",
        "svg24": """    <line x1="12" y1="5" x2="12" y2="19" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5" y1="12" x2="19" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="8" y1="3" x2="8" y2="13" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3" y1="8" x2="13" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "remove",
        "category": "Panels",
        "desc": "Orthogonal «−» sign, centred and balanced",
        "svg24": """    <line x1="5" y1="12" x2="19" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="3" y1="8" x2="13" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "assign",
        "category": "Panels",
        "desc": "Assign the selection to a red receiving layer",
        "svg24": """    <rect x="4" y="16" width="16" height="4" rx="0.5" fill="none" stroke="#FF0000" stroke-width="1.5" />
    <rect x="6.5" y="4" width="11" height="5" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <path d="M 12 9 L 12 14 M 9.5 12 L 12 14.5 L 14.5 12" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="11" width="11" height="3" fill="none" stroke="#FF0000" stroke-width="1" />
    <rect x="4" y="2.5" width="8" height="4" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <path d="M 8 6.5 L 8 9.5 M 6.5 8.2 L 8 9.7 L 9.5 8.2" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "update",
        "category": "Panels",
        "desc": "Update scene: cyclic frame with a return vector and a red viewpoint",
        "svg24": """    <path d="M 19 8 A 8 8 0 1 0 20 12" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 16 8 L 19 8 L 19 5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 12.5 5.5 A 5.5 5.5 0 1 0 13.5 8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 10.5 5.5 L 12.5 5.5 L 12.5 3.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "purge",
        "category": "Panels",
        "desc": "Purge: list of items with the unused one marked in red",
        "svg24": """    <line x1="5" y1="6" x2="15" y2="6" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5" y1="12" x2="19" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5" y1="18" x2="13" y2="18" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 17 4 L 21 8 M 21 4 L 17 8" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <line x1="3" y1="4" x2="10" y2="4" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3" y1="8" x2="13" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3" y1="12" x2="9" y2="12" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 11.5 2.5 L 14 5 M 14 2.5 L 11.5 5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "add-color",
        "category": "Panels",
        "desc": "Plain colour swatch (2 to 11) with a «+» badge in the lower quadrant",
        "svg24": """    <rect x="3.5" y="3.5" width="13" height="13" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <path d="M 18 15.5 V 20.5 M 15.5 18 H 20.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2" y="2" width="9" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <path d="M 10 12.5 H 13.5 M 12 10.5 V 14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "add-texture",
        "category": "Panels",
        "desc": "Swatch with a texture pattern (2 to 11) and a «+» badge",
        "svg24": """    <rect x="3.5" y="3.5" width="13" height="13" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="3.5" y1="8.5" x2="8.5" y2="3.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3.5" y1="13.5" x2="13.5" y2="3.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="7.5" y1="16.5" x2="16.5" y2="7.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 18 15.5 V 20.5 M 15.5 18 H 20.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2" y="2" width="9" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="2" y1="5.5" x2="5.5" y2="2" stroke="#000000" stroke-width="0.75" stroke-linecap="round" />
    <line x1="2" y1="9" x2="9" y2="2" stroke="#000000" stroke-width="0.75" stroke-linecap="round" />
    <line x1="5.5" y1="11" x2="11" y2="5.5" stroke="#000000" stroke-width="0.75" stroke-linecap="round" />
    <path d="M 10 12.5 H 13.5 M 12 10.5 V 14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "tag",
        "category": "Panels",
        "desc": "BIM technical tag with a «+» badge",
        "svg24": """    <path d="M 4 5 L 11 5 L 15 9 L 8 16 L 4 16 Z" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <circle cx="6.5" cy="7.5" r="1.5" fill="#000000" />
    <path d="M 18 15.5 V 20.5 M 15.5 18 H 20.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <path d="M 2.5 3.5 L 7 3.5 L 10 6.5 L 5.5 11 L 2.5 11 Z" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <circle cx="4" cy="5" r="0.8" fill="#000000" />
    <path d="M 10 12.5 H 13.5 M 12 10.5 V 14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "untag",
        "category": "Panels",
        "desc": "BIM technical tag with a «−» badge",
        "svg24": """    <path d="M 4 5 L 11 5 L 15 9 L 8 16 L 4 16 Z" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <circle cx="6.5" cy="7.5" r="1.5" fill="#000000" />
    <line x1="15.5" y1="18" x2="20.5" y2="18" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <path d="M 2.5 3.5 L 7 3.5 L 10 6.5 L 5.5 11 L 2.5 11 Z" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <circle cx="4" cy="5" r="0.8" fill="#000000" />
    <line x1="10" y1="12.5" x2="13.5" y2="12.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "save-style",
        "category": "Panels",
        "desc": "Save style: style cube with a «+» badge",
        "svg24": """    <polygon points="9,4 15,7.5 9,11 3,7.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 3 7.5 L 3 13.5 L 9 17 L 15 13.5 L 15 7.5 M 9 11 L 9 17" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 18 15.5 V 20.5 M 15.5 18 H 20.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <polygon points="6,2.5 10.5,5 6,7.5 1.5,5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 1.5 5 L 1.5 9.5 L 6 12 L 10.5 9.5 L 10.5 5 M 6 7.5 L 6 12" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 10 12.5 H 13.5 M 12 10.5 V 14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },

    # ==========================================
    # 12. WINDOW CHROME
    # ==========================================
    {
        "name": "menu",
        "category": "Window Chrome",
        "desc": "Main menu (3 even horizontal bars)",
        "svg24": """    <line x1="4" y1="6" x2="20" y2="6" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="4" y1="12" x2="20" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="4" y1="18" x2="20" y2="18" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <line x1="2" y1="4" x2="14" y2="4" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="2" y1="8" x2="14" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="2" y1="12" x2="14" y2="12" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "more",
        "category": "Window Chrome",
        "desc": "More options (3 aligned dots)",
        "svg24": """    <circle cx="6" cy="12" r="1.5" fill="#000000" />
    <circle cx="12" cy="12" r="1.5" fill="#000000" />
    <circle cx="18" cy="12" r="1.5" fill="#000000" />""",
        "svg16": """    <circle cx="4" cy="8" r="1" fill="#000000" />
    <circle cx="8" cy="8" r="1" fill="#000000" />
    <circle cx="12" cy="8" r="1" fill="#000000" />"""
    },
    {
        "name": "chevron_down",
        "category": "Window Chrome",
        "desc": "Vertical expand chevron",
        "svg24": """    <path d="M 6 9 L 12 15 L 18 9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 4 6 L 8 10 L 12 6" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "chevron_right",
        "category": "Window Chrome",
        "desc": "Horizontal expand chevron",
        "svg24": """    <path d="M 9 6 L 15 12 L 9 18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 6 4 L 10 8 L 6 12" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "pop_window",
        "category": "Window Chrome",
        "desc": "Pop out as a separate window (overlapping frame)",
        "svg24": """    <rect x="4" y="8" width="12" height="12" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <path d="M 8 4 L 20 4 L 20 16 M 13 11 L 20 4" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="5.5" width="8" height="8" fill="none" stroke="#000000" stroke-width="1" />
    <path d="M 5.5 2.5 L 13.5 2.5 L 13.5 10.5 M 8.5 7.5 L 13.5 2.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "sidebar",
        "category": "Window Chrome",
        "desc": "Sidebar open: window frame with an active side division and red panel lines",
        "svg24": """    <rect x="3.5" y="4.5" width="17" height="15" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="9.5" y1="4.5" x2="9.5" y2="19.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5.8" y1="8.5" x2="7.5" y2="8.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5.8" y1="12" x2="7.5" y2="12" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="5.8" y1="15.5" x2="7.5" y2="15.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2.2" y="3" width="11.6" height="10" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="6.2" y1="3" x2="6.2" y2="13" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="3.7" y1="5.8" x2="4.9" y2="5.8" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <line x1="3.7" y1="8" x2="4.9" y2="8" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <line x1="3.7" y1="10.2" x2="4.9" y2="10.2" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "sidebar-closed",
        "category": "Window Chrome",
        "desc": "Sidebar closed: window frame with the side panel folded and a red active edge",
        "svg24": """    <rect x="3.5" y="4.5" width="17" height="15" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="9.5" y1="4.5" x2="9.5" y2="19.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <line x1="3.5" y1="4.5" x2="3.5" y2="19.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="3.5" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <rect x="2.2" y="3" width="11.6" height="10" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="6.2" y1="3" x2="6.2" y2="13" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <line x1="2.2" y1="3" x2="2.2" y2="13" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <circle cx="2.2" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "side_collapse",
        "category": "Window Chrome",
        "desc": "Fold the side panel towards the edge",
        "svg24": """    <line x1="4" y1="4" x2="4" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 16 7 L 11 12 L 16 17" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="2.5" y1="2.5" x2="2.5" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 11 4.5 L 7 8 L 11 11.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "side_expand",
        "category": "Window Chrome",
        "desc": "Unfold the side panel away from the edge",
        "svg24": """    <line x1="4" y1="4" x2="4" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 11 7 L 16 12 L 11 17" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="2.5" y1="2.5" x2="2.5" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 7 4.5 L 11 8 L 7 11.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "overflow_h",
        "category": "Window Chrome",
        "desc": "Bar overflow (double horizontal chevron «»»)",
        "svg24": """    <path d="M 7 6 L 13 12 L 7 18 M 13 6 L 19 12 L 13 18" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 4 4 L 8 8 L 4 12 M 8 4 L 12 8 L 8 12" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "overflow_v",
        "category": "Window Chrome",
        "desc": "Vertical overflow (double vertical chevron)",
        "svg24": """    <path d="M 6 7 L 12 13 L 18 7 M 6 13 L 12 19 L 18 13" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 4 4 L 8 8 L 12 4 M 4 8 L 8 12 L 12 8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },

    # ==========================================
    # 13. SHEET COMPOSER
    # ==========================================
    {
        "name": "arr_left",
        "category": "Sheet Composer",
        "desc": "Align left: red reference line and aligned bars",
        "svg24": """    <line x1="4" y1="3" x2="4" y2="21" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="7" y="6" width="12" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="7" y="14" width="8" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <line x1="2.5" y1="2" x2="2.5" y2="14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <rect x="4.5" y="4" width="8" height="3" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="4.5" y="9" width="5.5" height="3" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_right",
        "category": "Sheet Composer",
        "desc": "Align right: red reference line and aligned bars",
        "svg24": """    <line x1="20" y1="3" x2="20" y2="21" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="5" y="6" width="12" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="9" y="14" width="8" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <line x1="13.5" y1="2" x2="13.5" y2="14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <rect x="3.5" y="4" width="8" height="3" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="6" y="9" width="5.5" height="3" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_top",
        "category": "Sheet Composer",
        "desc": "Align top: red top reference line",
        "svg24": """    <line x1="3" y1="4" x2="21" y2="4" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="6" y="7" width="4" height="12" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="14" y="7" width="4" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <line x1="2" y1="2.5" x2="14" y2="2.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <rect x="4" y="4.5" width="3" height="8" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="9" y="4.5" width="3" height="5.5" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_bottom",
        "category": "Sheet Composer",
        "desc": "Align bottom: red bottom reference line",
        "svg24": """    <line x1="3" y1="20" x2="21" y2="20" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="6" y="5" width="4" height="12" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="14" y="9" width="4" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <line x1="2" y1="13.5" x2="14" y2="13.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <rect x="4" y="3.5" width="3" height="8" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="9" y="6" width="3" height="5.5" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_hcenter",
        "category": "Sheet Composer",
        "desc": "Align horizontal centre: red vertical centre axis",
        "svg24": """    <line x1="12" y1="3" x2="12" y2="21" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <rect x="5" y="6" width="14" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="8" y="14" width="8" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <line x1="8" y1="2" x2="8" y2="14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <rect x="3.5" y="4" width="9" height="3" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="5.5" y="9" width="5" height="3" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_vcenter",
        "category": "Sheet Composer",
        "desc": "Align vertical centre: red horizontal centre axis",
        "svg24": """    <line x1="3" y1="12" x2="21" y2="12" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="1.5, 2.25" />
    <rect x="6" y="5" width="4" height="14" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="14" y="8" width="4" height="8" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <line x1="2" y1="8" x2="14" y2="8" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-dasharray="1, 1.5" />
    <rect x="4" y="3.5" width="3" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="9" y="5.5" width="3" height="5" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_dist_h",
        "category": "Sheet Composer",
        "desc": "Distribute horizontally with equal red gaps",
        "svg24": """    <rect x="3.5" y="5" width="3" height="14" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="10.5" y="5" width="3" height="14" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="17.5" y="5" width="3" height="14" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="6.5" y1="12" x2="10.5" y2="12" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="13.5" y1="12" x2="17.5" y2="12" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2.5" y="3.5" width="2" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="7" y="3.5" width="2" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="11.5" y="3.5" width="2" height="9" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="4.5" y1="8" x2="7" y2="8" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <line x1="9" y1="8" x2="11.5" y2="8" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "arr_dist_v",
        "category": "Sheet Composer",
        "desc": "Distribute vertically with equal red gaps",
        "svg24": """    <rect x="5" y="3.5" width="14" height="3" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="5" y="10.5" width="14" height="3" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="5" y="17.5" width="14" height="3" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="12" y1="6.5" x2="12" y2="10.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="12" y1="13.5" x2="12" y2="17.5" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="3.5" y="2.5" width="9" height="2" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="3.5" y="7" width="9" height="2" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="3.5" y="11.5" width="9" height="2" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="8" y1="4.5" x2="8" y2="7" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <line x1="8" y1="9" x2="8" y2="11.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "arr_duplicate",
        "category": "Sheet Composer",
        "desc": "Duplicate: a frame and its offset copy, dashed",
        "svg24": """    <rect x="4" y="4" width="11" height="11" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="9" y="9" width="11" height="11" rx="0.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="7.5" height="7.5" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="6" y="6" width="7.5" height="7.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-dasharray="1, 1.5" />"""
    },
    {
        "name": "arr_group",
        "category": "Sheet Composer",
        "desc": "Group items in the sheet composer",
        "svg24": """    <rect x="3.5" y="3.5" width="17" height="17" rx="0.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <rect x="6" y="6" width="5" height="5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="13" y="13" width="5" height="5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <rect x="2" y="2" width="12" height="12" fill="none" stroke="#FF0000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <rect x="3.5" y="3.5" width="3.5" height="3.5" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="9" y="9" width="3.5" height="3.5" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "arr_ungroup",
        "category": "Sheet Composer",
        "desc": "Ungroup items in the sheet composer",
        "svg24": """    <rect x="3.5" y="3.5" width="17" height="17" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />
    <path d="M 8 8 L 5 5 M 16 16 L 19 19 M 16 8 L 19 5 M 8 16 L 5 19" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2" y="2" width="12" height="12" fill="none" stroke="#000000" stroke-width="1" stroke-dasharray="1, 1.5" />
    <path d="M 5.5 5.5 L 3.5 3.5 M 10.5 10.5 L 12.5 12.5 M 10.5 5.5 L 12.5 3.5 M 5.5 10.5 L 3.5 12.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "arr_lock",
        "category": "Sheet Composer",
        "desc": "Lock: a frame with its corner pinned (red dot)",
        "svg24": """    <rect x="4" y="4" width="16" height="16" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <circle cx="4" cy="4" r="2" fill="#FF0000" />
    <path d="M 12 11 C 12 9.5, 14 9.5, 14 11 L 14 13 M 11 13 L 15 13 L 15 17 L 11 17 Z" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2.5" y="2.5" width="11" height="11" fill="none" stroke="#000000" stroke-width="1" />
    <circle cx="2.5" cy="2.5" r="1.3" fill="#FF0000" />
    <path d="M 8 7 C 8 6, 9.5 6, 9.5 7 L 9.5 8.5 M 7 8.5 L 10.5 8.5 L 10.5 11.5 L 7 11.5 Z" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />"""
    },
    {
        "name": "comp_vista",
        "category": "Sheet Composer",
        "desc": "Model view: sheet frame with an isometric cube inside",
        "svg24": """    <rect x="3" y="3" width="18" height="18" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <polygon points="12,7 16,9.5 12,12 8,9.5" fill="#FF0000" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 8 9.5 L 8 14.5 L 12 17 L 16 14.5 L 16 9.5 M 12 12 L 12 17" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <rect x="2" y="2" width="12" height="12" fill="none" stroke="#000000" stroke-width="1" />
    <polygon points="8,4.5 11,6.2 8,8 5,6.2" fill="#FF0000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 5 6.2 L 5 9.8 L 8 11.5 L 11 9.8 L 11 6.2 M 8 8 L 8 11.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "comp_norte",
        "category": "Sheet Composer",
        "desc": "Drawing north symbol (technical needle with a red tip)",
        "svg24": """    <circle cx="12" cy="13" r="8" fill="none" stroke="#000000" stroke-width="1.5" />
    <polygon points="12,5 15,13 12,11" fill="#FF0000" stroke="#FF0000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="12,5 9,13 12,11" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,21 15,13 12,15" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="12,21 9,13 12,15" fill="#000000" stroke="#000000" stroke-width="1" stroke-linejoin="round" />""",
        "svg16": """    <circle cx="8" cy="8.5" r="5.5" fill="none" stroke="#000000" stroke-width="1" />
    <polygon points="8,3 10,8.5 8,7.5" fill="#FF0000" stroke="#FF0000" stroke-width="0.75" stroke-linejoin="round" />
    <polygon points="8,3 6,8.5 8,7.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,14 10,8.5 8,9.5" fill="none" stroke="#000000" stroke-width="0.75" stroke-linejoin="round" />
    <polygon points="8,14 6,8.5 8,9.5" fill="#000000" stroke="#000000" stroke-width="0.75" stroke-linejoin="round" />"""
    },
    {
        "name": "comp_leyenda",
        "category": "Sheet Composer",
        "desc": "Drawing legend: three swatches with lines of text",
        "svg24": """    <rect x="4" y="5" width="4" height="3" fill="#FF0000" />
    <line x1="11" y1="6.5" x2="20" y2="6.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="4" y="10.5" width="4" height="3" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="11" y1="12" x2="20" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <rect x="4" y="16" width="4" height="3" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="11" y1="17.5" x2="17" y2="17.5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2.5" y="3.5" width="2.5" height="2" fill="#FF0000" />
    <line x1="7" y1="4.5" x2="13.5" y2="4.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <rect x="2.5" y="7" width="2.5" height="2" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="7" y1="8" x2="13.5" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <rect x="2.5" y="10.5" width="2.5" height="2" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="7" y1="11.5" x2="11.5" y2="11.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "comp_escala",
        "category": "Sheet Composer",
        "desc": "Scale bar: alternating bar with the first unit in red",
        "svg24": """    <rect x="3" y="10" width="18" height="5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="3" y="10" width="4.5" height="5" fill="#FF0000" stroke="#000000" stroke-width="1.5" />
    <rect x="12" y="10" width="4.5" height="5" fill="#000000" />
    <line x1="3" y1="8" x2="3" y2="10" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="12" y1="8" x2="12" y2="10" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="21" y1="8" x2="21" y2="10" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <rect x="2" y="7" width="12" height="3.5" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="2" y="7" width="3" height="3.5" fill="#FF0000" stroke="#000000" stroke-width="1" />
    <rect x="8" y="7" width="3" height="3.5" fill="#000000" />
    <line x1="2" y1="5.5" x2="2" y2="7" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="8" y1="5.5" x2="8" y2="7" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="14" y1="5.5" x2="14" y2="7" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "comp_cajetin",
        "category": "Sheet Composer",
        "desc": "Title block with technical divisions and a red focus area",
        "svg24": """    <rect x="3" y="4" width="18" height="16" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="3" y1="12" x2="21" y2="12" stroke="#000000" stroke-width="1.5" />
    <line x1="12" y1="12" x2="12" y2="20" stroke="#000000" stroke-width="1.5" />
    <rect x="4" y="5" width="7" height="6" fill="#FF0000" opacity="0.8" />""",
        "svg16": """    <rect x="2" y="3" width="12" height="10" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="2" y1="8" x2="14" y2="8" stroke="#000000" stroke-width="1" />
    <line x1="8" y1="8" x2="8" y2="13" stroke="#000000" stroke-width="1" />
    <rect x="2.5" y="3.5" width="4.5" height="4" fill="#FF0000" opacity="0.8" />"""
    },
    {
        "name": "comp_flecha",
        "category": "Sheet Composer",
        "desc": "Bent technical annotation arrow with a red tip",
        "svg24": """    <path d="M 4 19 L 14 19 L 18 7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 14 7 L 18 7 L 18 11" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 2.5 13 L 9 13 L 12.5 4" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 9.5 4 L 12.5 4 L 12.5 7" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "comp_terreno",
        "category": "Sheet Composer",
        "desc": "Topographic contour lines with a red index contour",
        "svg24": """    <path d="M 3 18 C 7 14, 15 16, 21 12" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 3 13 C 8 8, 14 11, 21 7" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 4 7 C 9 4, 15 6, 20 3" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <path d="M 2 12.5 C 5 9.5, 10 11, 14 8.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2 9 C 5.5 5.5, 9.5 7.5, 14 5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2.5 5 C 6 3, 10 4, 13.5 2" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "comp_etiqueta",
        "category": "Sheet Composer",
        "desc": "Technical label with a leader line and a red dot",
        "svg24": """    <circle cx="4" cy="18" r="1.5" fill="#FF0000" />
    <path d="M 4 18 L 10 10 L 20 10" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <rect x="11" y="5" width="9" height="4" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />""",
        "svg16": """    <circle cx="2.5" cy="12.5" r="1" fill="#FF0000" />
    <path d="M 2.5 12.5 L 6.5 7 L 13.5 7" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <rect x="7.5" y="3.5" width="6" height="3" fill="none" stroke="#000000" stroke-width="1" />"""
    },
    {
        "name": "comp_perfil",
        "category": "Sheet Composer",
        "desc": "Terrain profile with a red grade level",
        "svg24": """    <line x1="3" y1="20" x2="21" y2="20" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 3 16 L 8 11 L 13 14 L 18 6 L 21 8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="18" cy="6" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="2" y1="13.5" x2="14" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2 11 L 5.5 7.5 L 9 9.5 L 12 4 L 14 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="12" cy="4" r="1" fill="#FF0000" />"""
    },
    {
        "name": "comp_nivel",
        "category": "Sheet Composer",
        "desc": "Level mark symbol: triangle on a red reference line",
        "svg24": """    <line x1="3" y1="16" x2="21" y2="16" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <polygon points="12,16 7,8 17,8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <polygon points="12,16 12,8 17,8" fill="#FF0000" />
    <line x1="12" y1="8" x2="12" y2="3" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <line x1="2" y1="12" x2="14" y2="12" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <polygon points="8,12 4.5,6.5 11.5,6.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <polygon points="8,12 8,6.5 11.5,6.5" fill="#FF0000" />
    <line x1="8" y1="6.5" x2="8" y2="2.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "comp_llamada",
        "category": "Sheet Composer",
        "desc": "Detail callout: split circle with a red quadrant",
        "svg24": """    <circle cx="14" cy="9" r="6" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="8" y1="9" x2="20" y2="9" stroke="#000000" stroke-width="1.5" />
    <path d="M 14 3 A 6 6 0 0 1 20 9 L 14 9 Z" fill="#FF0000" />
    <path d="M 9.5 13 L 4 19" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        "svg16": """    <circle cx="10" cy="6" r="4" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="6" y1="6" x2="14" y2="6" stroke="#000000" stroke-width="1" />
    <path d="M 10 2 A 4 4 0 0 1 14 6 L 10 6 Z" fill="#FF0000" />
    <path d="M 7 9 L 3 13" stroke="#000000" stroke-width="1" stroke-linecap="round" />"""
    },
    {
        "name": "dimension_chain",
        "category": "Sheet Composer",
        "desc": "Chain of consecutive dimensions with red nodes",
        "svg24": """    <line x1="3" y1="12" x2="21" y2="12" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="3" y1="7" x2="3" y2="17" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="10" y1="7" x2="10" y2="17" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="21" y1="7" x2="21" y2="17" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="10" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <line x1="2" y1="8" x2="14" y2="8" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="2" y1="5" x2="2" y2="11" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="7" y1="5" x2="7" y2="11" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="14" y1="5" x2="14" y2="11" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="7" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "dimension_baseline",
        "category": "Sheet Composer",
        "desc": "Running dimensions from a red common baseline",
        "svg24": """    <line x1="4" y1="3" x2="4" y2="21" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 4 8 L 12 8 M 10 6 L 12 8 L 10 10 M 12 5 L 12 11" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 4 16 L 20 16 M 18 14 L 20 16 L 18 18 M 20 13 L 20 19" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="2.5" y1="2" x2="2.5" y2="14" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2.5 5.5 L 8 5.5 M 6.5 4 L 8 5.5 L 6.5 7 M 8 3.5 L 8 7.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 2.5 11 L 13.5 11 M 12 9.5 L 13.5 11 L 12 12.5 M 13.5 9 L 13.5 13" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "dimension_radius",
        "category": "Sheet Composer",
        "desc": "Radius dimension with a red centre and a vector to the arc",
        "svg24": """    <path d="M 5 20 A 15 15 0 0 1 20 5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="5" cy="20" r="1.5" fill="#FF0000" />
    <line x1="5" y1="20" x2="16" y2="9" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 12 9 L 16 9 L 16 13" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 3 13 A 10 10 0 0 1 13 3" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="3" cy="13" r="1" fill="#FF0000" />
    <line x1="3" y1="13" x2="10.5" y2="5.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 8 5.5 L 10.5 5.5 L 10.5 8" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "dimension_diameter",
        "category": "Sheet Composer",
        "desc": "Full diameter dimension with opposite arrows and the Ø symbol",
        "svg24": """    <circle cx="12" cy="12" r="7.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <line x1="4" y1="20" x2="20" y2="4" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 6.5 15 L 4 20 L 9 17.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 17.5 9 L 20 4 L 15 6.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <circle cx="8" cy="8" r="5" fill="none" stroke="#000000" stroke-width="1" />
    <line x1="2.5" y1="13.5" x2="13.5" y2="2.5" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <path d="M 4 10.5 L 2.5 13.5 L 5.5 12" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <path d="M 12 5.5 L 13.5 2.5 L 10.5 4" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "dimension_angular",
        "category": "Sheet Composer",
        "desc": "Angle dimension with an arc and red arrows",
        "svg24": """    <line x1="4" y1="19" x2="20" y2="19" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <line x1="4" y1="19" x2="17" y2="5" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 15 19 A 11 11 0 0 0 12.5 10" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 15 16.5 L 15 19 L 12.5 19" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <line x1="2.5" y1="13.5" x2="13.5" y2="13.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <line x1="2.5" y1="13.5" x2="11.5" y2="3.5" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 10.5 13.5 A 8 8 0 0 0 8.5 7.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <path d="M 10.5 11.5 L 10.5 13.5 L 8.5 13.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "image",
        "category": "Sheet Composer",
        "desc": "Image: frame with a minimal landscape and a red sun",
        "svg24": """    <rect x="3" y="4" width="18" height="16" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <path d="M 3 17 L 9 11 L 14 15 L 18 10 L 21 14" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="7" cy="8" r="1.5" fill="#FF0000" />""",
        "svg16": """    <rect x="2" y="3" width="12" height="10" fill="none" stroke="#000000" stroke-width="1" />
    <path d="M 2 11 L 6 7 L 9.5 10 L 12 7.5 L 14 10" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="5" cy="5.5" r="1" fill="#FF0000" />"""
    },
    {
        "name": "refresh",
        "category": "Sheet Composer",
        "desc": "Update the document's views",
        "svg24": """    <path d="M 19 8 A 8 8 0 1 0 20 12" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 16 8 L 19 8 L 19 5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="12" cy="12" r="1.5" fill="#FF0000" />""",
        "svg16": """    <path d="M 12.5 5.5 A 5.5 5.5 0 1 0 13.5 8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 10.5 5.5 L 12.5 5.5 L 12.5 3.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="8" cy="8" r="1" fill="#FF0000" />"""
    },
    {
        "name": "export_pdf",
        "category": "Sheet Composer",
        "desc": "Export PDF: technical sheet with a red output vector",
        "svg24": """    <path d="M 14 3 L 5 3 L 5 21 L 19 21 L 19 8 Z" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 14 3 L 14 8 L 19 8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="round" />
    <path d="M 9 14 L 17 14 M 14 11 L 17 14 L 14 17" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />""",
        "svg16": """    <path d="M 9.5 2 L 3 2 L 3 14 L 13 14 L 13 5.5 Z" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 9.5 2 L 9.5 5.5 L 13 5.5" fill="none" stroke="#000000" stroke-width="1" stroke-linejoin="round" />
    <path d="M 6 9.5 L 11.5 9.5 M 9.5 7.5 L 11.5 9.5 L 9.5 11.5" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />"""
    },
    {
        "name": "print_preview",
        "category": "Sheet Composer",
        "desc": "Print preview: sheet with a dashed red print margin",
        "svg24": """    <rect x="3.5" y="3.5" width="17" height="17" rx="0.5" fill="none" stroke="#000000" stroke-width="1.5" />
    <rect x="6.5" y="6.5" width="11" height="11" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-dasharray="1.5, 2.25" />""",
        "svg16": """    <rect x="2" y="2" width="12" height="12" fill="none" stroke="#000000" stroke-width="1" />
    <rect x="4.5" y="4.5" width="7" height="7" fill="none" stroke="#FF0000" stroke-width="1" stroke-dasharray="1, 1.5" />"""
    }
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>IngeTrazo - Icon Catalog (24px and 16px)</title>
  <style>
    :root {{
      --bg-light: #f8fafc;
      --card-light: #ffffff;
      --text-light: #0f172a;
      --border-light: #e2e8f0;
      
      --bg-dark: #0f172a;
      --card-dark: #1e293b;
      --text-dark: #f8fafc;
      --border-dark: #334155;
    }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      margin: 0;
      padding: 24px;
      background: var(--bg-light);
      color: var(--text-light);
      transition: background 0.2s, color 0.2s;
    }}
    body.dark {{
      background: var(--bg-dark);
      color: var(--text-dark);
    }}
    header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      border-bottom: 2px solid var(--border-light);
      padding-bottom: 16px;
    }}
    body.dark header {{
      border-color: var(--border-dark);
    }}
    h1 {{
      margin: 0;
      font-size: 22px;
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .badge {{
      background: #ff0000;
      color: white;
      font-size: 11px;
      padding: 3px 8px;
      border-radius: 999px;
      font-weight: 600;
    }}
    .controls {{
      display: flex;
      gap: 12px;
      align-items: center;
    }}
    button {{
      background: #000000;
      color: white;
      border: none;
      padding: 8px 14px;
      border-radius: 6px;
      font-weight: 600;
      cursor: pointer;
    }}
    body.dark button {{
      background: #ffffff;
      color: #000000;
    }}
    .category {{
      margin-bottom: 32px;
    }}
    .category-title {{
      font-size: 15px;
      font-weight: 700;
      margin-bottom: 12px;
      color: #ff0000;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 16px;
    }}
    .card {{
      background: var(--card-light);
      border: 1px solid var(--border-light);
      border-radius: 8px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    body.dark .card {{
      background: var(--card-dark);
      border-color: var(--border-dark);
    }}
    .card-header {{
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      font-weight: 700;
    }}
    .card-key {{
      color: #ff0000;
      font-family: monospace;
    }}
    .card-desc {{
      font-size: 12px;
      color: #64748b;
      margin: 0;
      line-height: 1.4;
    }}
    body.dark .card-desc {{
      color: #94a3b8;
    }}
    .preview-row {{
      display: flex;
      align-items: center;
      gap: 12px;
      background: rgba(125,125,125,0.06);
      padding: 10px;
      border-radius: 6px;
      justify-content: space-around;
    }}
    .icon-box {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4px;
    }}
    .icon-label {{
      font-size: 10px;
      font-weight: 600;
      color: #64748b;
    }}
    .icon-wrapper {{
      display: flex;
      align-items: center;
      justify-content: center;
      border: 1px dashed rgba(125,125,125,0.3);
      background: #ffffff;
      border-radius: 4px;
    }}
    body.dark .icon-wrapper {{
      background: #1e293b;
    }}
  </style>
</head>
<body>
  <header>
    <h1>IngeTrazo 3D CAD <span class="badge">{total} ICONS (24px and 16px)</span></h1>
    <div class="controls">
      <span>Style: <strong>#000000</strong> + <strong>#FF0000</strong></span>
      <button onclick="document.body.classList.toggle('dark')">Light / Dark</button>
    </div>
  </header>

  {sections}

</body>
</html>
"""

def generate_preview():
    categories = {}
    for icon in ICONS:
        cat = icon["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(icon)
        
    sections_html = []
    for cat, icons in categories.items():
        cards_html = []
        for icon in icons:
            name = icon["name"]
            desc = icon["desc"]
            
            cards_html.append(f"""
        <div class="card">
          <div class="card-header">
            <span>{name}</span>
            <span class="card-key">{name}.svg</span>
          </div>
          <p class="card-desc">{desc}</p>
          <div class="preview-row">
            <div class="icon-box">
              <div class="icon-wrapper" style="width:36px; height:36px;">
                <img src="24px/{name}.svg" width="24" height="24" alt="{name} 24" />
              </div>
              <span class="icon-label">24px (1x)</span>
            </div>
            <div class="icon-box">
              <div class="icon-wrapper" style="width:56px; height:56px;">
                <img src="24px/{name}.svg" width="48" height="48" alt="{name} 24 2x" />
              </div>
              <span class="icon-label">24px (2x)</span>
            </div>
            <div class="icon-box">
              <div class="icon-wrapper" style="width:36px; height:36px;">
                <img src="16px/{name}.svg" width="16" height="16" alt="{name} 16" />
              </div>
              <span class="icon-label">16px (1x)</span>
            </div>
            <div class="icon-box">
              <div class="icon-wrapper" style="width:56px; height:56px;">
                <img src="16px/{name}.svg" width="32" height="32" alt="{name} 16 2x" />
              </div>
              <span class="icon-label">16px (2x)</span>
            </div>
          </div>
        </div>""")
        
        sections_html.append(f"""
    <div class="category">
      <div class="category-title">{cat} ({len(icons)})</div>
      <div class="grid">
        {''.join(cards_html)}
      </div>
    </div>""")
    
    html = HTML_TEMPLATE.format(total=len(ICONS), sections=''.join(sections_html))
    (BASE_DIR / "preview.html").write_text(html, encoding="utf-8")
    print(f"Wrote preview.html with {len(ICONS)} icons.")

def main():
    DIR_24.mkdir(parents=True, exist_ok=True)
    DIR_16.mkdir(parents=True, exist_ok=True)
    
    print(f"Generating {len(ICONS)} icons at 24px and 16px...")
    
    for icon in ICONS:
        name = icon["name"]
        
        # 24px
        content_24 = TEMPLATE_24.format(name=name, content=icon["svg24"])
        (DIR_24 / f"{name}.svg").write_text(content_24, encoding="utf-8")
        
        # 16px
        content_16 = TEMPLATE_16.format(name=name, content=icon["svg16"])
        (DIR_16 / f"{name}.svg").write_text(content_16, encoding="utf-8")
        
    print(f"Done: {len(ICONS)*2} SVG files in {DIR_24} and {DIR_16}.")
    generate_preview()

if __name__ == "__main__":
    main()
