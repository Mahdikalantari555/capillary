# Vision

## The problem

Earth observation runs on Python: rasterio for files, NumPy for arrays,
xarray for labelled grids, dask for chunking, GDAL underneath everything.
It works, and it has three structural costs.

**Correctness is conventional, not enforced.** Nothing stops a script from
computing NDVI with the wrong bands, averaging over cloud, forgetting the
reflectance scale factor, or aligning two grids that do not share a CRS.
These errors do not crash; they publish.

**Deployment is heavy.** A minimal EO tool drags an interpreter, GDAL and
hundreds of megabytes of wheels. Startup is measured in hundreds of
milliseconds before the first pixel is read. Shipping a tool to a field
laptop, a satellite-adjacent edge box or a browser is painful.

**Agents write this code now.** A growing share of geospatial code is
drafted by AI agents. Python's dynamic, convention-heavy stack gives an
agent little to check against: no declared effects, no band semantics, no
validity tracking. The agent produces plausible code; the human inherits
the silent errors.

## The bet

Blood is an agent-first systems language: explicit effects and failures in
signatures, compile-time ownership without a GC, fast checking, property
tests, and small native binaries. Capillary applies those properties to
gridded Earth-observation data.

The name is the thesis. A capillary is where exchange happens in a body,
and how water moves through soil and plant tissue. Capillary is the thin,
typed layer where satellite data becomes a decision — small enough to
audit, fast enough to disappear.

## Who it is for

1. **Remote-sensing researchers** who need reproducible, auditable
   processing over Sentinel-2/Landsat time series, and who are tired of
   environment drift.
2. **Agent builders** who need geospatial operations with declared
   capabilities, typed errors and JSON/MCP surfaces.
3. **Tool builders** shipping CLI utilities, WASM viewers and edge
   processors that cannot carry GDAL.

## Principles

- **Semantics over syntax.** Band, scene, CRS, time, nodata and units are
  types and values, not comments.
- **Invalid is a value.** Masked/nodata/out-of-domain pixels are tracked
  explicitly through every operation and reported in every statistic.
- **Lazy by default, deterministic always.** Computations build a chunk
  graph; execution order and floating-point reduction order are specified,
  so results reproduce bit-for-bit on the same inputs.
- **Compose, do not reinvent.** GeoTIFF/COG I/O comes from blood-geo
  `geoio`; geometry and CRS from `geo`; grid kernels may come from
  geo-blood. Capillary's contribution is the data model and EO semantics.
- **Oracle or it did not happen.** Every numeric claim is checked against
  GDAL/NumPy/xarray on real data.
- **Small surface, complete core.** Cover the EO workflow end to end —
  search, read, mask, index, aggregate, write — rather than cloning all
  of NumPy.

## What success looks like

A researcher replaces a rasterio+xarray script with a Capillary program
that starts in milliseconds, ships as one small binary, refuses the three
most common silent errors at compile or load time, and produces numbers
that match GDAL exactly where they should. An agent can generate that
program from the API docs alone and the checker catches its mistakes
before any data is read.
