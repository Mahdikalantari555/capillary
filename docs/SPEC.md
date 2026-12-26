# Specification

Capillary is a foundational geospatial library for Blood, covering raster
and vector data in one typed system. This document is the contract;
docs/ROADMAP.md sequences the work, docs/API.md fixes the surface.

## 1. Geometry

- OGC Simple Features types: Point, LineString, Polygon, MultiPoint,
  MultiLineString, MultiPolygon, GeometryCollection; XY, XYZ, XYM, XYZM.
- Validity checking and repair with explicit reporting; invalid geometry
  is a value with a reason, never a silent surprise downstream.
- Predicates: intersects, contains, within, touches, crosses, overlaps,
  disjoint, equals, covers — DE-9IM based.
- Constructive operations: buffer, intersection, union, difference,
  symmetric difference, convex hull, centroid, simplify, snap, clip.
- Measures: length, area, distance, bearing, with CRS-aware units.
- Codecs: WKB/EWKB, WKT/EWKT, GeoJSON geometry.
- Oracle: GEOS via Shapely.

## 2. CRS and coordinates

- EPSG registry subset covering global and common national systems,
  extensible by data, not code.
- Transforms between geographic, projected and geocentric coordinates;
  datum shifts where defined; axis order explicit, never guessed.
- Every geometry, grid and feature table carries its CRS. Operations
  between different CRSs fail unless explicitly reprojected.
- Oracle: PROJ via pyproj.

## 3. Spatial indexing and tiling

- STR R-Tree for feature and tile lookup; Hilbert ordering for storage.
- H3 hexagonal indexing; quadkey and XYZ tile addressing.
- Vector tiles (MVT) encoding/decoding; raster tile pyramids; PMTiles and
  MBTiles containers; range-request friendly layouts throughout.

## 4. Raster and grids

- Typed ND arrays (`u8 u16 u32 i16 i32 f32 f64 bool`), views, broadcasting,
  reductions — the NumPy core geospatial work needs.
- Named dimensions with coordinates (x, y, time, band, …), alignment by
  name, explicit resampling and reprojection — the xarray core.
- Validity per pixel: Valid, Nodata, Masked(reason), OutOfDomain,
  propagated through every operation and reported in every statistic.
- Lazy chunked execution: fused elementwise chains, bounded memory,
  deterministic reductions, parallel scheduler.
- Kernels: focal statistics, morphology, distance transform, labelling,
  contours, hillshade/slope/aspect, least-cost path.

## 5. Vector data

- Feature tables with typed attribute schemas and geometry column.
- Spatial joins, overlay, dissolve, clip, nearest neighbour, aggregation.
- Attribute filtering and expression evaluation with typed errors.

## 6. Raster-vector operations

- Zonal statistics over polygons, including time series, with valid
  fractions per zone and date.
- Rasterisation (burn polygons with explicit rules), vectorisation
  (polygonise classified rasters), sampling, masking by geometry,
  contours from grids.

## 7. Formats

Read and write, with conformance/oracle tests per format:

- Raster: GeoTIFF/COG (classic and BigTIFF, tiled/striped, None/LZW/
  Deflate/ZSTD, Predictor 2/3, overviews, ranged window reads)
- Vector: GeoJSON/GeoJSONSeq, FlatGeobuf, GeoPackage, Shapefile,
  KML/GPX, GeoParquet
- Tiles: PMTiles, MBTiles, MVT
- Interchange: raw arrays, JSON, CSV with geometry

Format I/O composes blood-geo `geoio`/`pmtiles` where strong; gaps are
fixed upstream. Malformed input always yields typed errors, never traps.

## 8. Earth observation

- Sensor registry: Sentinel-2 and Landsat first; band identity, wavelength,
  resolution, scale/offset, nodata and units as types.
- Scene model with acquisition time, tile, footprint and processing level.
- Cloud/shadow masking (SCL for Sentinel-2) with documented class mapping.
- Spectral indices (NDVI, NDWI, EVI, NDRE, NBR, …) with band validation
  and validity propagation.
- STAC search and typed asset access; ranged COG reads fetch only needed
  tiles.

## 9. Execution and deployment

- Pure core packages compile to WebAssembly with no imports.
- CLI as a single small native binary; every command supports `--json`.
- MCP server exposing operations to agents with typed inputs/outputs.
- Machine-readable API manifest and `llms.txt` generated from signatures.

## 10. Errors, effects, provenance

- Public functions declare capabilities (`needs`) and typed failures
  (`fails`). No hidden file, network or clock access.
- Errors carry stable codes, human messages and fix hints.
- Every dataset carries provenance: sources, processing steps, versions.
  Results can explain how they were made.

## 11. Non-goals

- Full GDAL driver zoo; formats are added by demand with tests.
- Cartographic rendering and map styling (tiles yes, styling no).
- General linear algebra/FFT beyond geospatial kernels.
- Distributed cluster execution in v1; single machine, many cores.
- Reimplementing what upstream Blood projects already do well.
