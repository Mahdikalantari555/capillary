# Roadmap

A real plan: phased, each phase independently useful, oracle-tested and
benchmarked. Estimates assume one focused developer-agent pair; they are
planning aids, not promises. No phase starts before the previous phase's
acceptance criteria pass.

## Phase 0 — Foundations (weeks 1–2)

Workspace, pinned Blood toolchain, CI, package skeleton, error/provenance
types, conformance test harness with recorded fixtures.

Acceptance: CI green; README example compiles; oracle harness runs.

## Phase 1 — Raster core (weeks 3–6)

`capillary.array` and `capillary.grid`: typed ND arrays, named dimensions,
coordinates, validity, alignment, statistics. GeoTIFF/COG reading through
blood-geo `geoio` with pixel-exact Rasterio parity on Sentinel-2 bands.

Acceptance: NumPy/xarray oracle tests; CRS mismatch fails loudly;
windowed reads touch only intersecting tiles.

## Phase 2 — Earth observation (weeks 7–10)

Sensor registry, Sentinel-2 scene model, reflectance scaling, SCL cloud
masking, spectral indices with band validation. Landsat next.

Acceptance: NDVI/masked statistics match oracle on real scenes; wrong-band
index call is a typed error; benchmark vs rasterio+NumPy published.

## Phase 3 — Vector core (weeks 11–16)

Geometry, validity, predicates, constructive operations, CRS transforms,
spatial index, feature tables, spatial joins and overlay — composing
blood-geo `geo`, filling gaps upstream.

Acceptance: Shapely/GEOS and PROJ oracle suites; invalid geometry is
reported and repairable; spatial join benchmark vs GeoPandas.

## Phase 4 — Raster-vector and time series (weeks 17–20)

Zonal statistics, rasterisation, polygonisation, sampling, masking,
multi-date time series with per-zone/date valid fractions.

Acceptance: parity with Rasterio/shapely oracle on recorded fields and
96-date series; cloudy/empty zones reported explicitly.

## Phase 5 — Formats and tiles (weeks 21–26)

GeoJSON, FlatGeobuf, GeoPackage, Shapefile, GeoParquet; MVT, PMTiles,
MBTiles, tile pyramids; ranged reads everywhere.

Acceptance: roundtrip and conformance tests per format; a tile pipeline
from raw data to PMTiles in one binary; fuzz corpora with no traps.

## Phase 6 — Execution engine (weeks 27–32)

Lazy chunk graph, fusion, memory budget, deterministic parallel scheduler,
WASM build of pure packages.

Acceptance: bit-identical results at 1 and N threads; budget respected on
oversized scenes; WASM module with no imports; benchmark report.

## Phase 7 — STAC, CLI, MCP (weeks 33–36)

STAC search, remote COG windows, full CLI with `--json`, MCP server,
generated API manifest and `llms.txt`.

Acceptance: an agent given only the manifest completes the documented
zonal NDVI workflow; JSON schemas versioned and tested.

## Phase 8 — 0.1 release and community (weeks 37–40)

Documentation site, examples gallery, conformance suite published,
benchmark report, tagged 0.1, announcement in the Blood community with
honest caveats and an invitation to contribute.

Acceptance: external user can install, run examples and file issues
against documented behaviour.

## After 0.1

- 0.5: reprojection/warping polish, more sensors, classification helpers,
  terrain and hydrology kernels with bloodsheds, DuckBlood interop.
- 1.0: API stability commitment, full conformance suites, long-term
  toolchain tracking, governance for upstream/downstream projects.
- Ongoing: upstream PRs to blood-geo/geo-blood, Blood version tracking,
  benchmark regression tracking in CI.

## Working rhythm

- Weekly: one milestone slice merged with oracle tests and changelog.
- Per phase: benchmark note with method and caveats; community update.
- Always: fixes go upstream where the code lives; Capillary never forks
  quietly.

## Registered future work (2026-12-26)
- Sentinel-1 (GRD + RTC, VV/VH, orbit/incidence metadata, terrain
  correction hooks) must be added; GeoDataEngine MPC download currently
  needs GDAL Python bindings for S1 clipping, Capillary must not.
- Support all data: optical (S2, Landsat, HLS), SAR (S1), DEM, land
  cover, vector (GeoJSON, FlatGeobuf, GeoPackage, Shapefile, GeoParquet),
  tiles (MVT/PMTiles), STAC.
- GDAL replacement strategy: own format codecs + CRS math + warp/resample
  kernels, oracle-tested against GDAL; no GDAL/PROJ runtime dependency.
- Final form: single small cross-platform binary (native + WASM),
  no Python, no system geospatial stack.
- Performance focus: implement Python bottlenecks natively — zonal
  statistics, masking, index computation, resampling, rasterisation,
  polygonisation, time-series reduction.
