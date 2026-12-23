# Rafiya Afroz — Architecture portfolio

The portfolio home is `public/index.html`. The project categories are independent pages: Residence, High-rise, Urban, Housing, Institutions (School and Auditorium), Commercial (Hotel), and Thesis.

The professional portrait is the latest supplied photo in `public/assets/portfolio/rafiya-afroz.webp`. The About & CV page (`public/about.html`) presents résumé-derived professional experience, education, skills and interests. Personal identification, private contact information, reference contact details and conflicting résumé entries were omitted; the original résumé is not published. Non-thesis categories are intentionally unpopulated until the corresponding project files are supplied.

The complete KEPZ thesis is under `public/thesis/`; its old routes redirect to the nested routes. All previous geometry, renders, drawings, links and 16 model options remain intact. Shared portfolio styling and navigation behaviour are in `public/portfolio.css` and `public/portfolio.js`. To add work, add project cards to the appropriate category page and put the approved project images and documents under a new folder in `public/assets/`. Empty category pages have noindex metadata until work is added.

## KEPZ thesis — original development documentation

# KEPZ Tech University — façade study

Thesis project by Rafiya Afroz, with AI-assisted facade explorations. The site compares the native slab geometry, Option A, Option B, and three refinements (B1 deep shade, B2 framed light, B3 sculptural arrival).

Vercel serves the dependency-free static contents of `public/`. The viewer uses WebGL2 with a software rasterizer fallback.

## Source and derived files

- `public/source/AFROZ.skp` and `public/source/thesis lvl 8 Dwg.dwg`: original source CAD files from Rafiya's Drive folder. `site-plan-original.webp`: attached photograph.
- `public/assets/site-plan.svg` and `site-plan.dxf`: semantic hand-trace of the photographed drawing, not measured or georeferenced. DXF drawing units are unspecified.
- `public/source/site-plan-interpretation.blend`: independent diagrammatic relief model; not the slab model.
- `public/source/variant-*.blend`: editable Blender scenes, derived from the original slab geometry. Proposed facade dimensions require orientation, programme, detailing, thermal and structural verification.
- `study/`: trace, export and render scripts, and proposed variant parameters. Render scripts expect geometry.json and output folders in their working directory; the deployed geometry.bin is gzip-compressed JSON.

Rafia has given permission to publish the original thesis drawings and models. No general open-source or copyright licence is granted. Meier's buildings are precedents only; these are independent design interpretations, not works by Richard Meier.

## Concept C — Learning terraces

Current design after Rafiya's review of Option B. Default interactive view loads the compressed triangle mesh exported from the same Blender model used for the nine render views. The source slab elevations are shifted by +1.2192 m. Conceptual additions include multi-floor frames, terracotta shading, three capped junctions with intermediate learning terraces, two split-level courtyards, and a raised entry plaza with reflecting pools. The CAD site linework embedded in the SKP was recovered and approximately rotated/translated into slab coordinate space; the public/semi-public courtyard allocation is a working interpretation. The SVG diagrams are annotated concept drawings, not verified survey/construction drawings. Dimensions, support, fire egress, accessible circulation, rain protection and drainage need architectural coordination.

Current model: `public/source/concept-C-learning-terraces.blend`. Renders, annotated plans, conceptual section and compressed mesh: `public/assets/concept-c/`. Earlier designs are retained as an archive.

## D1–D3 — Lines and planes

Three alternative spatial compositions respond to Rafiya's second critique. All use the original slab geometry and Concept C site design (+4 ft building datum), and add roof-plane completions and exterior framework for five highlighted junction groups. The roof plates are proposed architectural envelope, not additional enclosed floors. D1 uses continuous bronze ribbons, D2 asymmetrical terracotta/stone planes, D3 green porous screens. The roof comparison uses extracted source slab polygons, retaining the original roof skylight and the sloping perimeter. D2 is a working recommendation, not a final selection.

Each option has an editable Blender file and a matching compressed triangle mesh, and six matched visualizations in `public/assets/compositions/`. Campus axonometric views are Blender Cycles renders; other views are depth-buffered shaded renders of the same exported actual geometry, with the elevation isolating the academic bar. The repository retains all previous options. Exact CAD registration, support, headroom, internal circulation, accessibility, egress, and drainage remain subject to architectural validation.

## P1 — The Rising Forum

Latest arrival study on D2 interlocking planes; native slab levels, completed interlock envelopes and two split-level courts are retained. The plaza has eight nominal 152.4 mm risers in four paired rises, broad intermediate landings, an approximately 28 m ceremonial stair, five reflecting basins, student seats, planting and a nominal 1:20 graded promenade with landings. The upper terrace meets the +1.2192 m building datum. All plaza geometry is conceptual; CAD registration, route clearances, drainage, basin hydraulics, water safety and structural support remain unverified.

Model: `public/source/P1-rising-forum.blend`; render views, level diagrams, layout coordinates and compressed triangle mesh: `public/assets/rising-forum/`. Generation scripts: `study/design_plaza.py` and `study/draw_plaza.py`.

## Current development — D2.1–D2.3, P2/P3

The latest static site has separate routes for overview, matched elevations, entry plazas, campus/interlocks, interactive 3D, archive and files. The full prior P1 site remains at `/archive`; earlier fragment URLs redirect there (except `#model`, which opens the new all-iteration explorer). No earlier published assets were removed.

Five new models share the native slab geometry and four-foot podium datum. D2.1 explores continuous lines crossing sparse vertical blades; D2.2 explores deep asymmetrical frames and furnished intermediate junction decks; D2.3 explores selective porous screens. Matched façade views use P1 and the same refined courtyard landscape. P2 and P3 both use D2.2: the former staggers stairs, reflecting basins and social islands; the latter has two flights of four risers with event-oriented seating. Recommended direction: D2.2 + P2. Public court's raised zone is an event forum; semi-public court has smaller study pockets. The original slab, five caps and court datums are retained. Exact floor connections, site registration, accessible clearances, structural detailing, hydrology, drainage, water edges and egress remain conceptual and need verification.

Source: `study/design_next.py`, `draw_next.py`, `render_next.cpp`, `raster_next.py` and `render_next_people.py`. Model data and actual rendered images/diagrams under `public/assets/next-study/{D21,D22,D23,P2,P3}`. Editable Blender scenes in `public/source/*-next-study.blend`.

The public presentation uses descriptive architectural names; the original iteration codes remain in source filenames and stable model identifiers for traceability. Earlier design studies are preserved in the Design evolution section.
