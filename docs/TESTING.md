# Testing

## Oracle principle

Capillary's numbers are checked against the tools it replaces, on real
data, before any claim is made.

| Behaviour | Oracle |
|---|---|
| GeoTIFF/COG reading, metadata, windows | Rasterio/GDAL |
| Array arithmetic, broadcasting, reductions | NumPy |
| Named dimensions, alignment, selection | xarray |
| Zonal statistics | Rasterio + shapely |
| Indices and masking | NumPy reference implementation |
| STAC search | Recorded catalogue responses |
| Geometry predicates/constructive ops | GEOS via Shapely |
| CRS transforms | PROJ via pyproj |
| Spatial joins/overlay | GeoPandas/Shapely |
| Vector formats and tiles | GDAL/ogr, tippecanoe where applicable |

Integer results must match exactly. Float results state their tolerance
in the test and justify it (summation order, resampling).

## Test data

Recorded Sentinel-2 scenes (tiled, zstd, Predictor 2, uint16, EPSG:32639)
are the primary fixture, including red/NIR/SCL bands and field polygons.
Small synthetic rasters cover edge cases: nodata, all-cloud, single pixel,
empty zone, CRS mismatch, malformed headers.

Large fixtures are not committed; tests fetch or generate them and verify
hashes. Small fixtures live in `tests/fixtures/` with provenance notes.

## Property tests

- Validity propagation: invalid in ⇒ invalid out, reason preserved
- Index bounds: NDVI of valid non-negative reflectance lies in [-1, 1]
- Alignment: aligning a grid with itself is identity
- Determinism: chunked reduction equals eager reduction bit-for-bit
- Roundtrip: write then read returns identical pixels and metadata

## Fuzzing

Malformed GeoTIFF, GeoJSON and STAC inputs must produce typed errors,
never traps. The fuzz corpus grows from every bug found in the wild,
starting with Predictor 2 on multi-byte samples.

## CI

`blood check`, `blood test`, `blood lint` on every push, with the pinned
toolchain. Oracle tests run in CI with recorded fixtures; network tests
are recorded, not live.
