# TILESET-001 — Rearrange a Tiled tilesheet without breaking existing maps

Build a visual tool that actually moves artwork in a tilesheet, not just
tiles in Tiled's palette. Each tile keeps its original ID while the user
drags it around. On Apply, the tool updates the PNG, tileset metadata and
affected maps together so the maps still look and behave the same. Future
Earth is the first real-world test; the tool should work without Nurples.

Status: **draft for Smith's review; not approved for implementation**.
Owner: unassigned; intended for a separate project if Smith sets one up.
This file is a handoff seed, not a decision about the future repo, license,
implementation language, or whether to contribute the tool upstream.

## Starting point

- Upstream Tiled: https://github.com/mapeditor/tiled. Its existing
  [Rearrange Tiles](https://www.mapeditor.org/2021/06/04/tiled-1-7-0-released.html#rearrange-tiles)
  changes palette order only, without moving pixels or changing tile IDs.
- Future Earth grew out of a 16×16 layout in `earth.tmx`, combining Tiny
  City, Industrial and Civic artwork. The generated Future Earth PNG/TSX
  and `staggered.tmx` are good first candidate inputs. Inventory the current
  Oryx project under `level-design/levels/01` before freezing the fixture;
  the development checkout may not contain the latest authoring files. Use
  copies, not live level assets. An authoring map that references the three
  source tilesets need not be rewritten simply because it built Future Earth.
- Prior art: [Nurples MAP-002](../MAP-002/TASK.md) and its
  [`tile_moves.py`](../../../nurples_tools/tile_moves.py) offer dry-run,
  simultaneous move/swap, stale-plan checks and a game-specific runtime ID
  binding. Reuse the ideas; the tool assumes a narrow DG map format and is
  not the standalone engine or a generic TMX rewriter.

## Proposed first release

1. **Pin identities when opening the sheet.** Snapshot the selected external
   image-based TSX, PNG, and declared map scope. Each movable tile carries
   `(selected tileset, original local ID)` and has a separate destination
   slot. No permanent UUIDs are needed for the initial workflow: snapshot
   the new IDs when a later session starts. Identical-looking tiles remain
   distinct; never infer identity from pixels, filenames or another sheet's
   source IDs.
2. **Edit the layout visually.** Show a native-pixel grid with nearest-
   neighbor zoom, old/current IDs, drag-to-move to a free slot, swap, and
   undo/redo. Stage a whole sequence of edits before saving. Preserve sheet
   dimensions, columns, tile size, margin and spacing in v1. Move RGBA pixels
   losslessly; a transparent slot with references or metadata isn't free.
   Deletion, insertion, merging duplicate tiles, and resizing the grid are
   later work, not implicit side effects of a move.
3. **Plan one simultaneous remap.** Derive the final old→new mapping before
   writing. For a `12 ↔ 47` swap, read both original slots/references once;
   do not run sequential replacements. Move per-tile properties, classes,
   terrain assignments, collision data and animations with their owners;
   rewrite the local tile IDs inside animation frames and other supported
   tileset references too. Preserve intentionally unrelated data.
4. **Find and update every declared consumer.** Scan explicitly chosen
   roots for maps and known dependencies, including maps not open in Tiled.
   Resolve the target TSX by path, not by display name. Rewrite supported
   tile layers and tile objects, including those nested in groups. Resolve
   each map's GIDs separately; separate all four flag bits before resolving
   the tileset and local ID, then put the original flags back on the new
   GID. Preserve empty GID 0 and all non-target tilesets. See Tiled's
   [GID reference](https://doc.mapeditor.org/en/stable/reference/global-tile-ids/).
   Qualify finite orthogonal TMX/CSV first, including multiple tilesets and
   external TSX. Inventory other encodings, map formats, chunked layers,
   templates and custom numeric references; refuse Apply if an affected
   consumer cannot be safely handled. State that maps outside the declared
   scope cannot be guaranteed, rather than silently treating them as updated.
5. **Preview, then apply with recovery.** Show the mapping, before/after
   sheet, roots scanned, maps and reference counts, unsupported consumers
   and the exact files to change. Preview and Cancel write no project files.
   Require affected Tiled documents to be saved and closed for the initial
   external-file workflow; recheck input fingerprints and scope before
   Apply. Stage and validate every replacement before touching originals.
   Use a recoverable backup/journal and rollback on partial failure; don't
   assume a set of file renames is atomic. Verify by reopening the result.

## Execution checklist

- TILESET-001-001 [ ] Confirm project ownership and review scope. Freeze a
  synthetic test set and copies of the current Future Earth inputs. Decide
  which on-disk formats the first release will claim to support.

- TILESET-001-002 [ ] Prototype the non-UI planner and recovery path. Decide
  whether a Tiled extension has the required image and save access, or a
  standalone editor is the simpler fit. A Tiled fork is not a prerequisite.

- TILESET-001-003 [ ] Provide the visual grid, remap preview and guarded
  Apply. Qualify move-to-empty, swap and a three-tile cycle; identical art
  with different metadata; an animation referencing a moved tile; a
  transformed tile; nested layers and tile objects; and a second map where
  the same TSX has a different `firstgid`. Exercise cancel, stale input,
  unsupported dependency and recovery from a deliberately interrupted save.

- TILESET-001-004 [ ] Show the tool on disposable Future Earth copies. Open
  the updated tileset and maps in Tiled and compare before/after map renders
  pixel-for-pixel, plus semantic checks for metadata, collision, transforms,
  and animation frame order and timing. Verify non-target files are unchanged
  and recovery restores originals byte-for-byte. Stop for review before any
  application to live assets or integration with the Nurples build.

Keep game-specific runtime tile IDs and active-tile behavior out of the
generic core. If the Nurples pilot uses a separate editor-to-runtime binding,
it must preserve that binding with an explicit adapter and verify the
compiled maps separately. No game, firmware, or hardware changes are part of
this draft. No repository or agent was created for this task.
