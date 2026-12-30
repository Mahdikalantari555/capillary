# Changelog

## Unreleased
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
