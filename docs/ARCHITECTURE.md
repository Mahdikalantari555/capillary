# Architecture

## Packages

Capillary is a Blood workspace. Each package has one responsibility and
declares the smallest capability set that allows it to work.

| Package | Responsibility | Capabilities |
|---|---|---|
| `capillary.array` | Typed ND arrays, views, broadcasting, reductions | none (pure) |
| `capillary.grid` | Named dimensions, coordinates, CRS, validity, alignment | none (pure) |
| `capillary.indices` | Spectral indices and masking rules | none (pure) |
| `capillary.zonal` | Polygon rasterisation interface, zonal/time-series stats | none (pure) |
| `capillary.io` | GeoTIFF/COG via blood-geo `geoio`, raw arrays, JSON | Fs, Clock, Scheduler |
| `capillary.sentinel2` | Scene/band model, SCL masking, sensor registry | Fs |
| `capillary.stac` | STAC search and asset access | Net, Clock |
| `capillary.exec` | Lazy chunk graph, scheduler, memory budget | Scheduler, Clock |
| `capillary.cli` | Command-line interface | Host |
| `capillary.mcp` | MCP server for agents | Net, Fs, Clock, Scheduler |

Pure packages must compile to WebAssembly with no imports. Anything that
touches the host lives behind `capillary.io`, `capillary.stac` or the CLI.

## Dependencies

- **blood-geo `geoio`** — GeoTIFF/COG reading and writing, ranged reads.
  Capillary does not reimplement TIFF. Gaps are fixed upstream by PR.
- **blood-geo `geo`** — geometry, CRS transforms, spatial index.
- **geo-blood kernels** — candidate source for grid kernels (distance
  transform, labelling, morphology) where licences and APIs fit (MIT).
- **Blood stdlib** — JSON, HTTP client for STAC, tasks for parallelism.

## Core types

```blood
pub struct Array<T> { shape: Vec<u64>, strides: Vec<u64>, data: Vec<T> }

pub enum Validity { Valid, Nodata, Masked(MaskReason), OutOfDomain }

pub struct Grid<T> {
    data: Array<T>
    dims: Vec<Dim>          // name + coordinates
    crs: Crs
    transform: Affine
    units: str
    validity: Array<Validity>
    provenance: Provenance
}

pub struct Band {
    sensor: SensorId
    name: str               // "B04"
    wavelength_nm: f64
    resolution_m: f64
    scale: f64
    offset: f64
    nodata: Option<f64>
    grid: Grid<f32>         // reflectance after scale/offset, or DN if raw
}

pub struct Scene {
    sensor: SensorId
    tile: str
    sensing_time: Timestamp
    crs: Crs
    bands: Vec<Band>
}
```

Exact signatures are fixed in docs/API.md as milestones land; the
invariants above are not negotiable: named dims, CRS on the grid,
validity always present, band semantics always attached.

## Execution model

1. User code builds a lazy graph: sources (COG windows, arrays), elementwise
   ops, indices, masks, reductions, zonal aggregates.
2. The planner fuses elementwise chains, chooses chunk sizes under the
   memory budget, and prunes source reads to intersecting tiles.
3. The scheduler executes chunks on a bounded pool. Reduction order is
   fixed by chunk index, so floating-point results are reproducible
   regardless of thread count.
4. `collect()` materialises a grid; `stats()` reduces without
   materialising; both report validity counts.

## Validity propagation

Validity is data, stored beside values and transformed by every op:

- elementwise: worst validity wins (`OutOfDomain` > `Masked` > `Nodata` >
  `Valid`), reason preserved
- resampling: a target pixel is valid only if its contributing source
  pixels meet the method's rule (nearest: the chosen pixel; average: all
  contributing pixels, unless `min_valid_fraction` is set)
- statistics: valid-only, with counts always returned
- writing: invalid pixels are written as the file's nodata value and the
  count is reported

## Error model

One error enum per package, composed at the CLI boundary. Every error has
a stable code (`capillary.grid.crs_mismatch`), a message and an optional
fix hint. Malformed input never traps.

## Testing architecture

Oracle tests generate expected outputs with Rasterio/NumPy/xarray from
recorded real scenes and compare exactly (integers) or within stated
tolerance (floats). Property tests cover validity propagation, dimension
alignment and index bounds. See docs/TESTING.md.
