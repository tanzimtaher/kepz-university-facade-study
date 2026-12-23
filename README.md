# KEPZ Tech University — façade study

Thesis project by Raffia Afroz, with AI-assisted facade explorations. The site compares the native slab geometry, Option A, Option B, and three refinements (B1 deep shade, B2 framed light, B3 sculptural arrival).

Vercel serves the dependency-free static contents of `public/`. The viewer uses WebGL2 with a software rasterizer fallback.

## Source and derived files

- `public/source/AFROZ.skp` and `public/source/thesis lvl 8 Dwg.dwg`: original source CAD files from Raffia's Drive folder. `site-plan-original.webp`: attached photograph.
- `public/assets/site-plan.svg` and `site-plan.dxf`: semantic hand-trace of the photographed drawing, not measured or georeferenced. DXF drawing units are unspecified.
- `public/source/site-plan-interpretation.blend`: independent diagrammatic relief model; not the slab model.
- `public/source/variant-*.blend`: editable Blender scenes, derived from the original slab geometry. Proposed facade dimensions require orientation, programme, detailing, thermal and structural verification.
- `study/`: trace, export and render scripts, and proposed variant parameters. Render scripts expect geometry.json and output folders in their working directory; the deployed geometry.bin is gzip-compressed JSON.

Raffia has given permission to publish the original thesis drawings and models. No general open-source or copyright licence is granted. Meier's buildings are precedents only; these are independent design interpretations, not works by Richard Meier.
