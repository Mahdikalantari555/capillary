# Capillary 🩸

**Gridded Earth-observation data in Blood — the rasterio + xarray + NumPy
stack, rebuilt agent-first.**

A capillary is the smallest blood vessel: where exchange actually happens.
It is also how water moves through soil and plants. Capillary moves
satellite data into decisions about land, crops and water — with types and
effects that make the classic remote-sensing mistakes unrepresentable:
mixed-up bands, silent nodata, wrong units, lost CRS, unmasked clouds,
and arrays whose dimensions nobody can name.

Capillary is written in [Blood](https://github.com/anomalyco/blood), the
agent-first systems language. It is designed so that an AI agent can write
correct geospatial code on the first try, and so that a human can audit
exactly what that code will read, compute and write before it runs.

> Status: design phase. This repository contains the complete specification.
> Implementation follows the milestones in [docs/ROADMAP.md](docs/ROADMAP.md).
> A first data point already exists: [blood-ndvi-bench](https://github.com/Mahdikalantari555/blood-ndvi-bench),
> NDVI over 2.16M Sentinel-2 pixels where Blood matched C and beat Rust and
> NumPy in that kernel.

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

## What it replaces, honestly

Capillary does not aim to clone all of NumPy, xarray and rasterio. It aims
to cover the Earth-observation core those tools are used for:

| Python today | Capillary |
|---|---|
| rasterio open/window/read | `capillary.io` GeoTIFF/COG windowed reads (via blood-geo `geoio`) |
| NumPy arrays and ufuncs | `capillary.array` typed ND arrays, broadcasting, reductions |
| xarray DataArray/Dataset | `capillary.grid` named dimensions, coordinates, alignment |
| dask chunking | lazy chunk graph with deterministic scheduling |
| rioxarray CRS handling | CRS as part of the grid type, explicit reprojection |
| spectral index recipes | `capillary.indices` NDVI/NDWI/EVI/NDRE with masking |
| zonal statistics scripts | `capillary.zonal` polygon statistics over time |
| STAC clients | `capillary.stac` typed search and asset access |
| notebooks | CLI + JSON + MCP for agents, examples for humans |

Out of scope for v1: general linear algebra, FFT, plotting, vector editing,
and arbitrary GDAL drivers. See [docs/SPEC.md](docs/SPEC.md) for non-goals.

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
