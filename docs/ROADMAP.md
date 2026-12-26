# Roadmap

Each milestone is independently useful, oracle-tested and benchmarked.
Do not start a milestone before the previous one's acceptance criteria pass.

## M0 — Skeleton

Workspace, pinned Blood toolchain, CI, package layout from
docs/ARCHITECTURE.md, `capillary --version`.

Acceptance: `blood check/test/lint` clean in CI; README example compiles.

## M1 — Arrays and validity

`capillary.array` with typed ND arrays, views, broadcasting, reductions.
Validity type and propagation rules as pure functions.

Acceptance: oracle tests vs NumPy for arithmetic/reductions; property
tests for broadcasting and validity propagation.

## M2 — Grids

Named dimensions, coordinates, CRS, affine transform, alignment with
typed mismatch errors, statistics with validity counts.

Acceptance: oracle tests vs xarray for sel/isel/align/stats on recorded
grids; CRS mismatch fails loudly in a test.

## M3 — GeoTIFF/COG I/O

`capillary.io` over blood-geo `geoio`: windowed reads, metadata, writing.
Sentinel-2 band files (tiled, zstd, Predictor 2, uint16) read exactly.

Acceptance: pixel-exact parity with Rasterio on recorded Sentinel-2 bands;
windowed read touches only intersecting tiles; write/read roundtrip.

## M4 — Sentinel-2 scenes and indices

Scene/band model, reflectance scaling, SCL cloud mask, NDVI/NDWI/EVI/NDRE
with band validation and validity propagation.

Acceptance: NDVI statistics match Rasterio/NumPy oracle on real scenes,
with and without cloud masking; wrong-band index call fails in a test.

## M5 — Lazy chunked execution

Chunk graph, fusion of elementwise chains, bounded memory, deterministic
reductions, parallel scheduler.

Acceptance: identical results at 1 and N threads; memory budget respected
on a scene larger than the budget; benchmark vs eager M4.

## M6 — Zonal statistics and time series

Polygon zonal stats and multi-date time series with per-zone/date valid
fractions. GeoJSON polygon input via blood-geo `geo`.

Acceptance: parity with a Rasterio/shapely oracle on recorded fields and
scenes; empty/cloudy zones reported explicitly.

## M7 — STAC and remote COG

STAC search, typed assets, ranged COG window reads over HTTP.

Acceptance: search against a public STAC catalogue in an integration test
(recorded responses for CI); remote window read fetches only needed tiles.

## M8 — CLI, JSON and MCP

Full CLI from docs/API.md, `--json` everywhere, MCP server, `llms.txt`
and generated API manifest.

Acceptance: an agent given only the manifest can complete the documented
NDVI zonal workflow; CLI JSON schemas are versioned and tested.

## M9 — Hardening and 0.1 release

Fuzz malformed GeoTIFF/STAC inputs, WASM build of pure packages,
documentation site, benchmark report, tagged release.

Acceptance: no traps on fuzz corpus; WASM module loads with no imports;
release notes with honest benchmark caveats.

## Later

Landsat and generic sensor registry, reprojection/warping polish,
additional indices, classification helpers, GPU kernels if Blood supports
them, distributed execution only if a real user needs it.
