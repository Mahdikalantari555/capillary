# Vision

## The ambition

Capillary is geospatial infrastructure in Blood: the layer other code is
written on top of — raster and vector data in one coherent, typed,
capability-declared system. It is not a complete remote-sensing tool;
applications and analyses are built on Capillary, not into it.

Not a port of GDAL, GEOS, PROJ, NumPy, xarray or PostGIS — a ground-up
foundation that learns from all of them and refuses their worst failure
modes: silent CRS mismatches, invalid geometry that propagates, nodata
that becomes zero, band mix-ups, format drivers that guess, and APIs an
agent cannot check before running.

The long-term goal is simple to state: **any geospatial program a person
or agent needs to write — reading a COG, joining fields to a time series,
tiling a city, masking clouds, transforming coordinates — should be
expressible on top of Capillary, correctly, in a small native binary with
no GDAL installation.**

## Why now

Three things changed at once.

1. **Blood exists.** An agent-first systems language with explicit effects
   and failures, compile-time ownership, fast checking and small binaries.
   Geospatial code is exactly where declared capabilities and typed errors
   pay off: files, networks, coordinates and units everywhere.
2. **Agents write geospatial code.** The API surface must be checkable:
   band semantics, CRS, validity and effects in signatures, not in
   comments and convention.
3. **The ecosystem is young.** Blood already has serious geospatial work —
   blood-geo (geometry, CRS, H3, format I/O, COG), geo-blood (oracle-tested
   grid kernels), bloodsheds (watershed analysis), DuckBlood (columnar
   geospatial SQL). What is missing is the unified foundation that makes
   them one system: a shared data model, shared validity and CRS semantics,
   conformance tests, and a maintained path from experiment to release.

Capillary is that foundation. It composes what exists, contributes fixes
upstream, and builds what is missing.

## Principles

- **One data model.** Geometry, grids, feature tables and tiles share CRS,
  validity, provenance and error semantics. Raster-vector operations are
  first-class, not glue code.
- **Semantics in types.** Band, CRS, units, dimension names and geometry
  validity are values the checker and runtime enforce.
- **Invalid is explicit.** Nodata, masked pixels, invalid geometry and
  out-of-domain results are tracked, never silently zeroed.
- **Standards, verified.** OGC Simple Features, GeoTIFF/COG, STAC,
  GeoParquet, FlatGeobuf, PMTiles — implemented against conformance and
  oracle tests, not against hope.
- **Pure core, declared edges.** Geometry, grids and kernels are pure and
  compile to WebAssembly. I/O and network access are capabilities.
- **Deterministic execution.** Chunked and parallel work reproduces
  bit-for-bit; reduction order is specified.
- **Compose, then complete.** Reuse blood-geo and geo-blood where strong;
  fix gaps upstream by PR; build the missing layers in Capillary.
- **Oracle or it did not happen.** GDAL, GEOS/Shapely, PROJ, NumPy and
  xarray are the reference until Capillary earns its own conformance suite.

## Who it is for

Researchers processing Earth-observation time series; engineers shipping
geospatial tools, tiles and edge processors; agent builders who need
typed, capability-declared geospatial operations; and the Blood community,
which deserves a geospatial foundation as serious as its language design.

## What success looks like

- A Sentinel-2 zonal time-series workflow, a vector-tile pipeline and a
  field-boundary spatial join all run from one small binary.
- The three classic silent errors — CRS mismatch, nodata contamination,
  wrong band — are caught before computation.
- Upstream Blood geospatial projects depend on Capillary's data model, and
  Capillary depends on their kernels and I/O. The ecosystem compounds.
- An agent given only the API manifest writes a correct program, and the
  checker catches its mistakes before any data is read.
