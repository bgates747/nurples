# Future Earth — building tilesheets

Two art-only Tiled tilesets for Earth phases. Each 128×128 atlas has an 8×8
grid of native 16×16 tiles, with no spacing or margin. Both use the same
11 opaque colors from the Agon 64-color palette and one fully transparent
entry. No dither, blending, or semitransparent pixels.

In Tiled, add `civic.tsx` and/or `industrial.tsx` as external tilesets.
Drag-select a **4×4 tile quadrant** in the Tilesets panel to stamp a
complete building. The sheets are building stamps, not autotiles.

| Sheet | Upper left | Upper right | Lower left | Lower right |
| --- | --- | --- | --- | --- |
| Civic | Office tower | Apartment megablock | Research complex | Communications HQ |
| Industrial | Assembly plant | Reactor station | Robotics factory | Refinery |

No roads, collision or spawn markers. The campaign map and runtime asset
catalog were not changed.

## Generation and native conversion

The built-in image generator created the two transparent artwork masters.
The project PNGs are their nearest-neighbor exports to 128×128, remapped
to the shared fixed palette without dithering, with alpha thresholded to
fully transparent or fully opaque. The civic communications stamp is placed
one pixel lower to keep its antenna inside the lower-right tile quadrant.

### Shared prompt

```text
Use case: stylized-concept
Asset type: transparent pixel-art tilesheet for Purple Nurples, a vertically scrolling top-down Agon arcade shooter. This is the actual game art atlas, not a scene, sketch, UI, or mockup.
Grid: square sheet exactly 128×128 logical game pixels, eight columns by eight rows of 16×16 tiles. If the output resolution is 1024×1024 this is an 8× integer nearest-neighbor enlargement, each game pixel an 8×8 square and each tile a 128×128 square. No visible grid, gaps, inset frame, tile outlines, headings or numbers. Treat the sheet as four equal 64×64 logical quadrants (4×4 tiles each); one substantial, distinct building per quadrant separated by clear alpha so Tiled rectangular selection can stamp any one building without touching another. Make each structure occupy roughly 52–60 logical pixels in width and 45–58 pixels in height so it visually spans several adjacent cells. Keep internal tile seams invisible. No roads, no landscape, no foundation background outside silhouettes. Actual transparent background (never a rendered checkerboard).
Projection: strict orthographic top-down arcade map, horizontal/vertical grid-aligned roofs, optionally a short bottom/south-facing facade the way classic top-down tiles depict architecture; no isometric diamonds, no vanishing point, no angled camera. Distinct roof silhouettes and machinery readable at the 128×128 logical size.
Style: authentic hand-placed 16-bit-era pixel clusters, crisp square pixels and flat solid color fills. Limit colors to these Agon-compatible swatches: navy #000055, dark teal #005555, neutral gray #555555, slate #5555AA, light gray #AAAAAA, ice #AAAAFF, white #FFFFFF, teal #00AAAA, aqua #55FFFF, amber #FFAA00, orange #FF5500. Restrained cyan and amber accents in solid blocks. Hard alpha and pixel edges; no gradients, soft shadows, bouncing light, bloom, dithering, painterly noise, fine realistic textures, antialiasing, signs or words.
```

### Civic sheet addition

```text
Primary request: futuristic large civic and commercial Earth district buildings, a very clear departure from small-town houses. Upper left: broad glass-and-ceramic corporate tower footprint, stepped rectangle with a central rooftop air-conditioning deck. Upper right: chunky arcology or apartment megablock, tiered wings around a square open roof court. Lower left: blocky research or civic complex, armored segmented roof around two solid cyan strips. Lower right: tall communications headquarters with wide landing roof and blocky antenna structures entirely within its footprint. Keep their bases and roof lines compatible with square map tiles. Four usable multi-tile building stamps, not one continuous town.
```

### Industrial sheet addition

```text
Primary request: futuristic large factories for the Earth industrial district, visually from the same tileset as the companion city blocks. Upper left: heavy assembly plant, broad sawtooth-like stepped roof built from orthogonal segments, two hard shaded loading doors facing south. Upper right: fusion utility station with a chunky rectangular casing, square central cooled reactor assembly, amber maintenance markings. Lower left: slab-roof robotics factory with rooftop box conduits and four large solid vents. Lower right: advanced refinery with two broad segmented tanks integrated into an angular rectilinear factory footprint and blocky connecting tubes. Different silhouettes, consistent scale and trim. Four usable multi-tile factory stamps, not one continuous scene.
```
