# Specification

## 1. Scope

Capillary is a Blood library plus CLI for gridded Earth-observation data.
Version 1 covers the Sentinel-2 workflow end to end and generalises to
other optical sensors through a sensor registry.

### In scope

- Typed ND arrays with named dimensions and coordinates
- Lazy chunked execution with deterministic reductions
- GeoTIFF/COG windowed reading and writing (via blood-geo `geoio`)
- Sentinel-2 scene model: bands, wavelengths, resolutions, scale/offset,
  nodata, SCL cloud masking, acquisition time, tile identity
- Spectral indices with validity propagation
- Zonal statistics over polygons, including time series
- STAC search and asset access
- CLI, JSON output and an MCP server for agents
- WebAssembly build of the pure compute core

### Non-goals (v1)

- General linear algebra, FFT, optimisation
- Plotting and interactive visualisation
- Vector editing, topology repair, full GIS
- Arbitrary GDAL drivers (only GeoTIFF/COG and raw arrays)
- SAR processing, atmospheric correction, classification models
- Distributed/cluster execution (single machine, many cores)

## 2. Data model

### 2.1 Array

`Array<T>` is an N-dimensional, row-major, typed array with a shape and
strides. Element types: `u8 u16 u32 i16 i32 f32 f64 bool`. Arrays are
values; mutation happens through explicit `mut` parameters. Views
(slicing, transposing named dimensions) do not copy.

### 2.2 Grid

`Grid<T>` is an `Array<T>` plus:

- named dimensions (`x`, `y`, `time`, `band`, …), each with coordinates
- a CRS (EPSG code plus WKT when available)
- an affine geotransform for spatial dimensions
- units and a long name
- a validity mask (see 2.4)
- provenance: source assets, processing steps, software version

Dimension names are part of the API contract: operations align by name,
never by position alone. Aligning grids with different CRS, resolution or
extent is an explicit operation (`reproject`, `resample`, `align`) that
fails with a typed error when it cannot be done safely.

### 2.3 Band and Scene

`Band` carries sensor identity: name (`B04`), central wavelength, bandwidth,
native resolution, scale, offset, nodata value and unit. `Scene` is a set
of bands sharing an acquisition: sensor, tile, sensing time, CRS, footprint
and processing level. Index functions accept bands and validate them:
NDVI requires a red and a near-infrared band; passing blue is a typed
error, not a wrong number.

### 2.4 Validity

Every grid carries validity per pixel: `Valid`, `Nodata`, `Masked(reason)`
or `OutOfDomain`. Operations propagate validity:

- arithmetic: invalid operand ⇒ invalid result, reason preserved
- indices: denominator zero or invalid input ⇒ `OutOfDomain`/`Nodata`
- statistics: computed over valid pixels only, and always report
  `valid`, `total` and `valid_fraction`
- a statistic over zero valid pixels is an error, never NaN

This is the single most important semantic in Capillary. It exists because
silent nodata/cloud contamination is the most common EO error.

## 3. Execution

Computations build a lazy graph of chunk operations. Chunks are spatial
tiles (default 256×256) and time slices. Execution is deterministic:
chunk order and reduction order are fixed by the graph, independent of
thread count. Parallelism uses a bounded worker pool; memory is bounded
by a configurable budget and the scheduler must respect it.

Windowed COG reads fetch only intersecting tiles. A computation over a
small polygon must not read a whole scene.

## 4. I/O

- GeoTIFF/COG read/write through blood-geo `geoio`, including zstd/deflate/
  LZW, tiled layouts, overviews and Predictor 2/3.
- Raw array export/import (`.npy`-compatible where feasible) for oracle
  testing and interchange.
- JSON for metadata, statistics and agent communication. Every CLI command
  supports `--json`.
- STAC: search by bbox, time range, collection and cloud cover; typed
  asset access; signed-URL handling delegated to the caller.

## 5. Errors and effects

All public functions declare `needs` (capabilities) and `fails` (typed
errors). Errors carry a machine-readable code, a human message and, where
possible, the fix. No panics on user data: malformed files, mismatched
grids and empty selections are typed errors.

## 6. CLI

`capillary` commands: `info`, `ndvi` (and other indices), `stats`,
`zonal`, `timeseries`, `search` (STAC), `convert`, `bench`. Each command
is a thin wrapper over the library API and supports `--json`.

## 7. Agent surface

- `llms.txt` and a machine-readable API manifest generated from signatures
- MCP server exposing info/indices/stats/zonal/search as tools with typed
  inputs and outputs
- Errors designed to be acted on by an agent without human translation

## 8. Compatibility

- Numeric parity with GDAL/Rasterio for reading, and with NumPy/xarray for
  array/grid semantics, verified by oracle tests.
- Blood toolchain pinned per release; breaking Blood changes are absorbed
  deliberately and recorded in CHANGELOG.md.
