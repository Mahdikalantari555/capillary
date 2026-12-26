# Benchmarks — 2026-12-26

Blood 0.0.23, release build, single machine, median of 7 end-to-end
CLI runs unless noted. Python: Rasterio/NumPy/Shapely in a venv.

| Workload | Capillary | Python | Notes |
|---|---|---|---|
| NDVI, real Sentinel-2 scene 1466×1471, GeoTIFF decode + stats | 118 ms | 490 ms script | In-process NumPy alone: 74 ms; Python total includes interpreter + imports |
| Zonal stats, 2000×2000 grid, 500 polygons | 41 ms | 902 ms in-process | Rasterio geometry_mask per polygon; identical checksum 249.75 |
| Temporal mean, 20×1000×1000 | 243 ms | 9 ms in-process | NumPy vectorised mean wins; Capillary includes synthetic data generation |

Binary: 533 KB, no runtime dependencies. The Python venv used for
comparison is 919 MB on disk.

Honest reading: Capillary wins where Python pays per-call and
per-polygon overhead (zonal statistics, CLI startup, deployment
size) and loses to NumPy on dense vectorised array math. That is
exactly the bottleneck profile it targets.

## Real use cases

1. **Field/farm zonal monitoring**: NDVI per parcel over a season —
   zonal stats + temporal reduction + SCL masking in one binary,
   deployable to a server or edge device without GDAL.
2. **Cloud-free scene screening**: read SCL/Fmask, compute valid
   fraction per AOI before downloading full scenes.
3. **Tile serving**: MVT encoding + PMTiles archives from vector
   data, no Tippecanoe/GDAL stack.
4. **Format conversion at the edge**: GeoPackage/FlatGeobuf/
   GeoParquet/Shapefile/GeoJSON interchange in a 0.5 MB binary.
5. **Agent tooling**: JSON CLI + typed errors + validity semantics
   make geospatial steps safe for AI agents to call.
6. **Browser/WASM geospatial**: pure packages for in-browser
   raster/vector work (CLI filesystem layer pending).

## Rust comparison (same synthetic workloads, hand-written Rust)

| Workload | Capillary (Blood) | Rust |
|---|---|---|
| Zonal 2000×2000, 500 polygons | 70 ms | 32 ms |
| Zonal heavy 8000×8000, 5000 polygons | 636 ms | 506 ms |
| Temporal mean 20×1000×1000 | 223 ms | 161 ms |

Binary size: Capillary 533 KB, Rust bench 469 KB. Checksums identical.

Honest reading: Rust is 1.3–2× faster on these kernels today.
Capillary does not beat GeoRust on raw speed or ecosystem maturity
(geo, gdal bindings, proj, geos, geozero are years ahead in breadth).
Its case is different: one unified raster+vector+EO model with
validity semantics, no GDAL/PROJ/GEOS runtime, one small binary,
and agent-first typed errors — versus assembling many crates plus
native bindings in Rust.

### After scanline optimisation (2026-12-26)

Zonal statistics now uses scanline fill instead of per-pixel
point-in-polygon; temporal mean accumulates grid-by-grid.

| Workload | Capillary | Rust hand-written | Rust geo crate |
|---|---|---|---|
| Zonal 2000×2000, 500 polygons | 37 ms | 32 ms | 29 ms |
| Zonal heavy 8000×8000, 5000 polygons | 572 ms | 506 ms | — |
| Temporal mean 20×1000×1000 | 207 ms | 161 ms | — |

Goal: beat the Rust standard on EO pipelines, not single kernels.
Remaining gap is compiler/codegen maturity, not algorithm choice.
Next: deterministic parallel chunking, f32 fast paths, and a full
pipeline benchmark (decode + mask + index + zonal + write) where
single-binary deployment is the differentiator.

### Full pipeline: NDVI + zonal on a real Sentinel-2 scene

`capillary ndvi-zonal nir08.tif red.tif zones.geojson` — decode two
GeoTIFF bands, NDVI with validity, zonal mean for 500 random zones,
one binary, JSON out. Python equivalent: Rasterio + NumPy +
geometry_mask per zone.

| | Capillary | Python |
|---|---|---|
| End-to-end | 186 ms | 1065 ms |
| Checksum | 254.7813285726142 | 254.78132857261502 |

This is the presentation workload: a complete EO pipeline with no
GDAL/Python environment, ~5.7× faster end-to-end here.

### Developer experience: compile times

Clean build, same machine:

| | Capillary (Blood, whole library+CLI, 6311 lines) | Rust bench (one file + geo crate) |
|---|---|---|
| Type check | 7.2 s (`blood check`) | 19.8 s (`cargo check`) |
| Release build | 11.4 s | 45.2 s clean |
| Test suite | 1.4 s (35 tests, cached) | — |
| Build artifacts | 1.5 MB workspace | 88 MB `target/` |
| Binary | 783 KB | 468 KB |

Rust incremental rebuild after touching one file: 0.3 s — faster
than Blood's full check. Blood's advantage is cold start: no
dependency tree to compile, because the core has no dependencies.

Parallel zonal (`bench-zonal-par`, 8 chunks, PoolTasks) measured
788 ms vs 543 ms single-threaded on this 4-core VM: data
generation and thread overhead dominate at this size. Parallelism
is available but not yet a win here; recorded honestly.

### Build profiles

| Profile | Build time | Binary | Zonal kernel |
|---|---|---|---|
| --dev | 2.3 s | 2.1 MB | 54 ms |
| --release | 11.4 s | 783 KB | 37 ms |
| --release --opt s | 13.2 s | 595 KB | 35 ms |
| --release --opt z | 10.7 s | 547 KB | 40 ms |
| --release --lto full | 26.6 s | 760 KB | 35 ms |

Distribution choice: `--opt s` (595 KB, no kernel loss).
Upstream Blood receipts show the same pattern: incremental
check is the headline (0.2 s one-line edit at 3.6M LOC),
warm object cache cuts builds ~10x, while full release codegen
still lags Cargo at very large scale.
