# Capillary 🩸

**Geospatial infrastructure in Blood — the layer other code is written on
top of, rebuilt agent-first.**

Capillary is infrastructure only: not a complete remote-sensing tool, and
not a port of Python libraries. It is the ground-up layer other programs
are written on top of — typed geometry and grids, CRS, spatial indexing,
format I/O, raster-vector operations, tiling, and Earth-observation
semantics in one coherent, capability-typed system. Applications,
analyses and decisions live in the code built on Capillary, not in
Capillary itself.

A capillary is the smallest blood vessel: where exchange actually happens.
It is also how water moves through soil and plants. Capillary moves
geospatial data — satellite scenes, field boundaries, networks, terrain —
to the programs built on top of it — with types and
effects that make the classic remote-sensing mistakes unrepresentable:
mixed-up bands, silent nodata, wrong units, lost CRS, unmasked clouds,
and arrays whose dimensions nobody can name.

Capillary is written in [Blood](https://github.com/anomalyco/blood), the
agent-first systems language. It is designed so that an AI agent can write
correct geospatial code on the first try, and so that a human can audit
exactly what that code will read, compute and write before it runs.

> Status: v0.3.0 released. Independent core (own GeoTIFF reader/writer, no
> GDAL/PROJ/GEOS dependency), STAC search client and multi-date cube with
> SCL masking and temporal reductions, 46 oracle-checked tests, CI on
> every push,
> Linux binary on the [releases page](https://github.com/Mahdikalantari555/capillary/releases).
> Honest benchmarks: [docs/BENCHMARK-2026-12-26.md](docs/BENCHMARK-2026-12-26.md).

## Install and use

### Python (no Blood needed)

Install the Python wrapper straight from GitHub:

```bash
pip install "git+https://github.com/Mahdikalantari555/capillary.git#subdirectory=python"
```

Download the binary for your platform from the
[releases page](https://github.com/Mahdikalantari555/capillary/releases)
(Linux today; macOS when its runner completes; Blood itself does not support
Windows yet), then either put `capillary` on your `PATH` or point
`CAPILLARY_BIN` at it:

```bash
curl -L -o capillary https://github.com/Mahdikalantari555/capillary/releases/download/v0.3.0/capillary-linux-x86_64
chmod +x capillary
export CAPILLARY_BIN="$PWD/capillary"
```

```python
import capillary

capillary.info("nir08.tif")
capillary.ndvi("nir08.tif", "red.tif")
capillary.ndvi_zonal("nir08.tif", "red.tif", "zones.geojson")
```

Results are typed dataclasses; failures raise `capillary.CapillaryError`
with Capillary's typed error message. Invalid pixels are never silent:
statistics always report valid count, total, and valid fraction.

### CLI binary

```bash
./capillary info scene.tif
./capillary ndvi nir08.tif red.tif
./capillary ndvi-zonal nir08.tif red.tif zones.geojson
```

JSON on stdout, one ~600 KB binary, no runtime dependencies.

### Blood library

Install the packages you need straight from Git:

```sh
blood pkg add --name cube   --path pkg/cube   github:Mahdikalantari555/capillary@v0.3.0
blood pkg add --name stac   --path pkg/stac   github:Mahdikalantari555/capillary@v0.3.0
blood pkg add --name grid   --path pkg/grid   github:Mahdikalantari555/capillary@v0.3.0
```

Transitive dependencies (`array`, `grid`, …) resolve automatically.
Available packages live under `pkg/` (`array`, `grid`, `cube`, `stac`,
`geotiff`, `indices`, `rastervector`, `eo`, `crs`, `geom`, and the format
packages). Pure packages also compile to WebAssembly.

## Why

Python's EO stack is powerful and slow to start, hard to ship, and silent
about its worst errors. A script that averages NDVI over cloudy pixels,
mixes B4 with B8, or treats DN as reflectance runs fine and produces a
plausible, wrong number. Capillary's bet:

1. **Semantics in types.** A `Band` knows its sensor, wavelength, resolution,
   scale/offset and nodata. A `Scene` knows its CRS and acquisition time.
   An index refuses bands that cannot form it.
2. **Effects in signatures.** Reading a COG, fetching a STAC catalogue and
   writing a file are declared capabilities, not surprises.
3. **Invalid is explicit.** Nodata, cloud-masked and out-of-domain pixels
   are values the type system tracks, never silent zeros or NaNs.
4. **Lazy and chunked by default.** Like xarray/dask, but with a typed
   dimension model and deterministic execution. Windowed COG reads fetch
   only the tiles a computation touches.
5. **Small native binaries.** One static executable, milliseconds to start,
   no interpreter, no GDAL installation, WebAssembly when needed.
6. **Agent-native surface.** Every operation has a machine-readable
   signature, a JSON form, and errors that say what to fix. An MCP server
   exposes the same operations to agents.

## What it covers

The infrastructure primitives, raster and vector together:

| Domain | Capillary |
|---|---|
| Geometry | Points, lines, polygons, multi-geometries, predicates, constructive ops, validity |
| CRS | EPSG registry, transforms, datum handling, explicit reprojection |
| Spatial indexing | R-Tree, H3, Hilbert ordering, tile addressing |
| Raster | Typed ND arrays, named dimensions, coordinates, lazy chunked execution |
| Vector data | Feature tables, attribute schemas, spatial joins, overlay |
| Raster-vector | Zonal statistics, masking, rasterisation, sampling, contours |
| Formats | GeoTIFF/COG, GeoJSON, FlatGeobuf, GeoPackage, Shapefile, GeoParquet, PMTiles/MBTiles |
| Earth observation | Sentinel-2/Landsat scene model, spectral indices, cloud masking, STAC |
| Tiling and serving | Vector/raster tiles, tile pyramids, range-request friendly layouts |
| Agent surface | CLI, JSON, MCP, machine-readable API manifest |

Capillary composes the existing Blood geospatial ecosystem (blood-geo,
geo-blood) where it is strong, fixes gaps upstream, and adds the missing
unified data model and semantics. See [docs/SPEC.md](docs/SPEC.md).

## Example (target API)

```blood
import capillary

pub fn main() fails { capillary.Error } {
    provide { std.sys.Host } {
        let scene = capillary.sentinel2.open_scene("scene/")?
        let ndvi = capillary.indices.ndvi(scene.band(.B08)?, scene.band(.B04)?)?
        let masked = ndvi.mask(scene.cloud_mask()?)?
        let stats = masked.stats()?
        std.sys.Stdio.write_out("mean NDVI ${stats.mean} over ${stats.valid} valid pixels\n")?
    }
}
```

## Documents

- [docs/VISION.md](docs/VISION.md) — why Capillary exists, who it is for
- [docs/SPEC.md](docs/SPEC.md) — the full specification
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — modules, data model, execution
- [docs/API.md](docs/API.md) — public API contract
- [docs/ROADMAP.md](docs/ROADMAP.md) — milestones with acceptance criteria
- [docs/TESTING.md](docs/TESTING.md) — oracle testing against GDAL/NumPy/xarray
- [docs/BENCHMARKS.md](docs/BENCHMARKS.md) — performance targets and method
- [AGENTS.md](AGENTS.md) — instructions for an agent implementing this spec

## License

MIT. Built with help from an AI agent, reviewed and published by a human.

## Status (2026-12-26)

Implemented and tested (35 tests): array, grid, indices, geotiff
(reader/writer, classic+BigTIFF, LZW/deflate/zstd, Predictor 2/3),
crs (UTM/Web Mercator), geom, rastervector (zonal stats, class masking),
kernels (resample, rasterise, polygonise, temporal mean), geojson,
index, eo (Sentinel-2/Landsat/HLS/Sentinel-1 registry, calibration, dB),
warp (UTM zone to zone), tiles (slippy math, MVT points), stac
(item/asset parsing), shapefile (polygon read/write), exec
(deterministic chunked stats), CLI (info/ndvi/ndvi-write).

Also implemented: wkb, pmtiles (v3 writer/reader), shapefile DBF
attributes, geopackage (direct SQLite parsing, GDAL-verified),
flatgeobuf (GDAL-verified), geoparquet (plain/uncompressed,
pyarrow-verified).

Known limits, tracked in docs/ROADMAP.md: GeoParquet compression and
dictionary encoding, Multi-geometry in WKB/GeoPackage, full STAC
search client, Sentinel-1 terrain correction, WASM CLI filesystem.
