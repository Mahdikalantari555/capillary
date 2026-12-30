# API contract

This is the target public API. Signatures are illustrative Blood; the
contract is the semantics. Each milestone in docs/ROADMAP.md turns part
of this document into compiled, tested code and updates this file to match.

## Geometry and CRS

```blood
geom.point(x, y, crs) / geom.polygon(rings, crs) / geom.from_wkt(text, crs)
geometry.is_valid() / geometry.repair() -> (Geometry, RepairReport)
geometry.intersects(other) / geometry.contains(other) / geometry.within(other)
geometry.buffer(distance) / geometry.intersection(other) / geometry.union(other)
geometry.area() / geometry.length() / geometry.centroid()
crs.transform(geometry, target_crs) / crs.transform(grid, target_crs)
```

Operations between different CRSs fail until explicitly transformed.

## Feature tables

```blood
feature.read_geojson(path) / feature.read_geopackage(path, layer)
table.filter(expr) / table.spatial_join(other, predicate) / table.overlay(other, op)
table.dissolve(by) / table.clip(mask) / table.nearest(other, k)
```

## Arrays

```blood
Array.zeros(shape) / Array.filled(shape, value) / Array.from_vec(shape, data)
array.shape() / array.ndim() / array.len()
array.slice(dim, range) / array.transpose(dims) / array.reshape(shape)
array.map(fn) / array.zip_map(other, fn)        // broadcasting by shape rules
array.sum() / array.mean() / array.min() / array.max() / array.percentile(q)
```

Broadcasting follows NumPy rules. Shape mismatch is a typed error.

## Grids

```blood
grid.dims() / grid.coord(dim) / grid.crs() / grid.transform()
grid.sel(dim, value) / grid.isel(dim, index) / grid.slice(dim, range)
grid.align(other) -> Grid        // fails on CRS/resolution mismatch
grid.reproject(crs, resolution) / grid.resample(method)
grid.mask(mask_grid, reason) / grid.where_valid()
grid.stats() -> Stats { mean, min, max, std, valid, total, valid_fraction }
```

Statistics over zero valid pixels fail with `capillary.grid.no_valid_pixels`.

## Sentinel-2

```blood
sentinel2.open_scene(dir) -> Scene
scene.band(.B04) -> Band          // typed band identity, not a string guess
scene.cloud_mask() -> Grid<bool>  // from SCL, documented class mapping
scene.rgb() / scene.false_colour()
```

Band access by enum prevents B4/B8 mix-ups. Reflectance scaling is applied
exactly once, at load, and recorded in provenance.

## Indices

```blood
indices.ndvi(nir: Band, red: Band) -> Grid<f32>
indices.ndvi_calibrated(nir: Band, red: Band, scale: f64, offset: f64) -> Grid<f32>  // reflectance = DN*scale+offset first; required when offset != 0 (Landsat C2 L2)
indices.ndwi(green, nir) / indices.evi(blue, red, nir) / indices.ndre(rededge, nir)
indices.normalised_difference(a, b)   // generic, validity-propagating
```

Each index validates band wavelengths and fails with a typed error when
given bands that cannot form it. Output range and invalid rules are
documented per index and property-tested.

## Cube (multi-date, implemented)

One band/variable observed on several dates, every layer on exactly
the same grid (`pkg/cube`, pure, deps: array + grid). Alignment is
exact affine equality, not a tolerance; resampling a near-aligned
layer onto the cube grid is an explicit caller step first.

```blood
cube.new(dates: Vec<str>, layers: Vec<grid.Grid>) -> Result<Cube, cube.Error>
cube.validate(c) -> Option<cube.Error>          // .None when valid
cube.scl_is_clear(class: f64) -> bool           // ESA SCL 2,4,5,6,7; unknown = masked
cube.apply_scl_mask(layer, classes: [f64]) -> Result<grid.Grid, cube.Error>
cube.temporal_mean(c) / temporal_min(c) / temporal_max(c) -> Result<grid.Grid, cube.Error>
cube.valid_count(c) -> Result<grid.Grid, cube.Error>
cube.date_stats(c) -> Result<Vec<cube.DateStat>, cube.Error>
```

Dates are ISO `YYYY-MM-DD` (RFC 3339 suffix allowed, as STAC items
carry), unique and strictly increasing. Validation rejects, with
typed errors: empty cube, dates/layers length mismatch, malformed,
duplicate or out-of-order dates, layer shape mismatch, unknown or
mismatched CRS, transform misalignment, and values/validity lengths
other than width*height. Every operation re-validates, so a
hand-built `Cube` cannot bypass the invariants.

Reductions accumulate grid-by-grid over valid pixels only. A pixel
valid on no date is `.Masked` in every reduction (including
`valid_count`), never a numeric zero in statistics. `date_stats`
reports every date; a fully masked date has `mean: .None`,
`valid_count: 0`, `valid_fraction: 0.0`. SCL masking only removes:
nodata stays nodata and a clear class never resurrects an invalid
pixel. Oracle: `tools/oracle_cube.py` (NumPy, same synthetic cube as
the in-package tests). Example: `examples/cube.md`.

Not yet: zonal time series per zone/date. `rastervector.zonal_stats`
returns `.None` when a zone has no valid pixels, discarding the
zone total, so a per-zone valid fraction cannot be reported
honestly for fully masked zones without a counts-always variant;
that is the next increment, not a silent approximation here.

## Zonal and time series

```blood
zonal.stats(grid, polygons) -> Vec<ZoneStats>
zonal.timeseries(scenes, polygons, index_fn) -> Table
```

Zone statistics report valid fraction per zone and date. A zone with no
valid pixels is reported as such, never as zero.

## I/O and STAC

```blood
io.read_geotiff(path, window?) -> Grid
io.write_geotiff(path, grid, options)
io.read_cog_window(url, bbox, overview?) -> Grid
stac.search(bbox, time_range, collection, max_cloud) -> Vec<Item>
stac.assets(item) -> Vec<Asset>
```

All I/O declares capabilities. Remote reads fetch only needed tiles.

## CLI

```sh
capillary info scene/red.tif --json
capillary ndvi --scene scene/ --mask-clouds --stats --json
capillary zonal --scene scene/ --polygons fields.geojson --index ndvi
capillary timeseries --scenes scenes/ --polygons fields.geojson --index ndvi
capillary search --bbox 48,31,49,32 --from 2020-01-01 --to 2020-12-31 --max-cloud 20
capillary bench
```

## Agent surface

`capillary mcp` serves the same operations as MCP tools. Tool inputs and
outputs are typed JSON mirroring the library types, including validity
counts and provenance. Errors return the stable error code plus fix hint.
