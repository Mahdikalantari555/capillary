# Architecture

## Packages

One Blood workspace; each package has one responsibility and the smallest
capability set that allows it to work. Pure packages compile to WASM with
no imports.

| Package | Responsibility | Caps |
|---|---|---|
| `capillary.geom` | Geometry types, validity, predicates, constructive ops, codecs | none |
| `capillary.crs` | EPSG registry, transforms, axis order | none |
| `capillary.index` | R-Tree, H3, Hilbert, tile addressing | none |
| `capillary.array` | Typed ND arrays, views, broadcasting, reductions | none |
| `capillary.grid` | Named dimensions, coordinates, validity, alignment | none |
| `capillary.kernels` | Focal/morphology/distance/labelling/contours/terrain | none |
| `capillary.feature` | Feature tables, schemas, spatial joins, overlay | none |
| `capillary.rastervector` | Zonal stats, rasterise, polygonise, sampling, masking | none |
| `capillary.indices` | Spectral indices and masking rules | none |
| `capillary.io` | GeoTIFF/COG and vector formats via blood-geo | Fs, Clock, Scheduler |
| `capillary.tiles` | MVT, PMTiles/MBTiles, tile pyramids | Fs, Clock, Scheduler |
| `capillary.eo` | Sensor registry, scene model, cloud masking | Fs |
| `capillary.stac` | STAC search and asset access | Net, Clock |
| `capillary.exec` | Lazy chunk graph, scheduler, memory budget | Scheduler, Clock |
| `capillary.cli` | Command-line interface | Host |
| `capillary.mcp` | MCP server for agents | Net, Fs, Clock, Scheduler |

## Relationship to the Blood ecosystem

Capillary composes, it does not fork:

- **blood-geo `geo`** — geometry, CRS, H3, MVT foundations.
- **blood-geo `geoio`/`pmtiles`** — format I/O and tile containers.
- **geo-blood** — oracle-tested grid kernels.
- **bloodsheds, DuckBlood, blood-landnav** — downstream and adjacent
  projects to interoperate with, not absorb.

Where an upstream package already meets the spec, Capillary depends on it
and adds the unified semantics (CRS, validity, provenance, errors) at its
own layer. Where it falls short, the fix goes upstream as a PR with tests —
as with GeoTIFF Predictor 2 for multi-byte samples, found by reading real
Sentinel-2 data through geoio. Capillary's own code is the data model,
the EO semantics, the execution engine and whatever the ecosystem lacks.

## Core types

```blood
pub struct Geometry { kind: GeomKind, coords: Vec<f64>, crs: Crs }
pub struct FeatureTable { schema: Schema, rows: Vec<Feature>, crs: Crs }

pub enum Validity { Valid, Nodata, Masked(MaskReason), OutOfDomain }

pub struct Grid<T> {
    data: Array<T>
    dims: Vec<Dim>            // name + coordinates
    crs: Crs
    transform: Affine
    units: str
    validity: Array<Validity>
    provenance: Provenance
}

pub struct Band {
    sensor: SensorId
    name: str                 // "B04"
    wavelength_nm: f64
    resolution_m: f64
    scale: f64
    offset: f64
    nodata: Option<f64>
    grid: Grid<f32>
}

pub struct Scene {
    sensor: SensorId
    tile: str
    sensing_time: Timestamp
    crs: Crs
    bands: Vec<Band>
}
```

Invariants: CRS always present; validity always present; dimension names
are contract; band semantics always attached; provenance always recorded.

## Execution

Lazy chunk graph over spatial tiles and time slices. The planner fuses
elementwise chains, prunes source reads to intersecting tiles/features,
and respects a memory budget. Reduction order is fixed by chunk index, so
results are bit-reproducible at any thread count.

## Validity and geometry validity

Raster validity propagates as specified in docs/SPEC.md. Vector geometry
validity is checked on load and after constructive operations; repair is
explicit and reported. Neither kind of invalidity ever becomes a silent
zero, NaN or dropped feature.

## Errors

One error enum per package, composed at boundaries. Stable codes
(`capillary.grid.crs_mismatch`), messages, fix hints. Malformed input
never traps; fuzz corpora guard every parser.

> Independence decision (2026-12-26): Capillary's core has no external
> geospatial dependency. GeoTIFF reading is Capillary's own
> (`pkg/geotiff`), after upstream geoio's Predictor 2 bug showed the risk
> of building a foundational library on a young single-author stack.
> blood-geo remains an ecosystem partner and optional adapter target,
> not a foundation.
