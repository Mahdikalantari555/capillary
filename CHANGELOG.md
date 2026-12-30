# Changelog

## 0.3.0 — 2026-12-30
- Multi-date cube (`pkg/cube`, first v0.3 increment): one
  band/variable over ordered ISO dates, layers required to share
  shape, known CRS and a bit-identical affine transform (exact
  equality; `grid.check_compatible` alone does not check the
  transform). Typed `cube.Error` for empty cube, length mismatch,
  malformed/duplicate/out-of-order dates, shape/CRS/transform
  mismatch and bad layer lengths; every operation re-validates.
  Sentinel-2 SCL masking (`scl_is_clear`: classes 2, 4, 5, 6, 7
  clear, unknown classes masked; nodata preserved, masking only
  removes). Temporal mean/min/max and valid-count reductions
  accumulated grid-by-grid over valid pixels only; pixels valid on
  no date are `.Masked`, never numeric zero. `date_stats` reports
  every date, fully masked dates explicit (`mean: .None`).
  Oracle-checked against NumPy (`tools/oracle_cube.py`, same
  synthetic cube as the in-package tests, agreement within 1e-12).
  Pure, deps array + grid only. Not yet: zonal time series (needs a
  counts-always `rastervector` variant so fully masked zones keep
  their total) and COG window reading. Example: `examples/cube.md`.
- STAC search client core (`pkg/stac`): typed `SearchQuery`/`Item`/`Asset`,
  `search_body` for `POST /search` (collections, bbox, datetime,
  `eo:cloud_cover` bound, limit), `parse_items` for ItemCollections
  (real asset keys + media types, explicit -1 for missing cloud cover),
  `find_asset`, `next_link` pagination. Pure, no I/O: fetching stays a
  declared capability of the caller. CLI: `stac-body`, `stac-items`.
  Oracle-checked 2026-12-30 against a live Earth Search response
  (id/collection/datetime/cloud/asset-count matched Python `json`
  exactly; the check caught and fixed a `rel:"collection"` false match).
  Example: `examples/stac-search.md`.
- Fix: NDVI calibration. `indices.ndvi_calibrated(nir, red, scale, offset)`
  applies reflectance = DN*scale+offset before NDVI; CLI `ndvi`,
  `ndvi-write` and `ndvi-zonal` accept `--landsat` (C2 L2 0.0000275/-0.2)
  or explicit `--scale/--offset`. Raw-DN NDVI was systematically wrong
  whenever the offset is non-zero (scene-mean error up to 0.15 on Landsat).
- Independent GeoTIFF reader (`pkg/geotiff`): classic TIFF, strips/tiles,
  none/deflate/zstd, Predictor 2/3, uint/int/float, planar chunky/separate,
  GeoKey EPSG, nodata. No external geospatial dependency in the core.
- Core packages array/grid/indices and CLI (`info`, `ndvi`).
- Tiny public-data fixtures near Isfahan (Sentinel-2, DEM) plus seeded
  random vector zones; no private data.

- Design phase: README, vision, specification, architecture, API contract,
  roadmap, testing and benchmark documents. No library code yet.
- Kernels: nearest/bilinear resampling, rasterise, polygonise,
  temporal mean. GeoJSON ring parser/writer. Spatial bbox index.
- GeoTIFF: BigTIFF reading and LZW decoding added.
