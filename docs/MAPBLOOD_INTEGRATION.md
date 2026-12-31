# MapBlood Ecosystem Integration

**Status:** Architecture baseline; implementation work is tracked in the MapBlood repository.  
**Date:** 2026-12-31

Companion design: [MapBlood ecosystem architecture](https://github.com/Mahdikalantari555/MapBlood/blob/feat/ecosystem-3d-foundation/docs/ECOSYSTEM_ARCHITECTURE.md).

## Responsibility boundary

Capillary is the geospatial data and computation engine. MapBlood is the visualization and interaction engine. Capillary must remain usable without MapBlood and must never import or depend on MapBlood.

Capillary owns:
- Typed arrays, grids, cubes, geometry, feature tables and CRS semantics.
- Raster/vector/point-cloud data access, format conformance and streaming windows.
- Earth-observation sensor/band semantics, calibration, masks and spectral indices.
- Validity, units, nodata, uncertainty metadata and provenance.
- Spatial and temporal operations, exact zonal statistics, terrain derivatives, viewshed and other analytical kernels.
- STAC discovery and portable dataset/asset descriptions.

MapBlood owns:
- 2D/3D map and scene rendering, globe/terrain cameras and GPU lifecycle.
- Visual styling, legends, temporal animation, layer composition and comparison.
- Pixel/feature picking, spectral-profile and uncertainty presentation.
- Point-cloud and volumetric rendering, shader UI, camera tours and Studio.
- Export of rendered scenes and interactive application controls.

## Interoperability

The existing CapillaryCube manifest consumed by MapBlood is the first supported interchange path: one variable, ordered date-indexed COG frames, optional categorical mask and optional uncertainty assets.

Evolve this contract additively. The next schema revision should carry:
- Schema identifier and semantic version.
- CRS, affine transform/grid identity and spatial extent.
- Variable/band identity, units, scale/offset and categorical semantics.
- Explicit nodata and validity/mask semantics.
- Acquisition time, sensor and processing metadata.
- Provenance and processing history references.
- Asset media types, roles and optional checksums.
- Optional statistics and display hints, clearly separated from authoritative data semantics.

Do not silently reinterpret missing CRS, units, vertical datum or coordinate axis order. Existing manifests must remain readable during migration. Unknown optional properties may be ignored; unsupported required features must return an actionable error.

## Implementation rules

1. Keep the authoritative manifest schema and producer-side validation in Capillary.
2. Keep MapBlood as a consumer; do not duplicate Capillary's scientific algorithms.
3. Publish small versioned JSON Schema fixtures and valid/invalid test manifests.
4. Test compatibility in both repositories using the same pinned fixtures.
5. Use COG/tiles/portable manifests as the baseline; optional direct WASM integration may accelerate local/browser workflows but must not become a mandatory dependency.
6. Preserve Capillary's independent core and MapBlood's dependency-free 2D core.
7. Mark every unimplemented capability as planned; never infer support from a design document.

## Planned shared acceptance suite

- Current CapillaryCube manifests load unchanged.
- CRS/grid/date/band/units/mask/uncertainty mismatches are detected explicitly.
- Validity and provenance survive export and MapBlood inspection.
- A multi-date EO example can be produced by Capillary and displayed by MapBlood without handwritten glue.
- A 3D terrain example uses Capillary-produced DEM/metadata while all camera and rendering logic remains in MapBlood.
- Producer and consumer fixtures run in CI without live network access.


## Terrain hand-off contract (proposed v1)

The first MapBlood 3D terrain consumer accepts a bounded EPSG:4326 COG DEM. To make Capillary-produced terrain explicit and reproducible, the producer-side manifest should use this additive contract:

```json
{
  "type": "CapillaryTerrain",
  "schemaVersion": "1.0.0",
  "asset": {
    "href": "dem.tif",
    "mediaType": "image/tiff; application=geotiff; profile=cloud-optimized",
    "role": "elevation"
  },
  "grid": {
    "crs": "EPSG:4326",
    "bounds": [-123.2, 37.1, -122.9, 37.5]
  },
  "elevation": {
    "units": "m",
    "verticalDatum": "EGM96",
    "nodata": -9999,
    "scale": 1,
    "offset": 0
  },
  "provenance": {
    "producer": "Capillary",
    "operation": "terrain-export"
  }
}
```

This is a proposed terrain-specific manifest and does not change the existing CapillaryCube schema. Its machine-readable draft is [schemas/capillary-terrain-v1.schema.json](../schemas/capillary-terrain-v1.schema.json), with an example at [tests/fixtures/capillary-terrain-v1.json](../tests/fixtures/capillary-terrain-v1.json). Capillary remains responsible for producing the DEM, declaring its horizontal CRS, vertical datum, units, NoData and scale/offset, and recording provenance. MapBlood validates and displays the manifest; it does not calculate or reinterpret terrain elevations. The current MapBlood DEM renderer supports EPSG:4326 only and does not reproject projected DEMs. Terrain manifests with missing CRS, vertical datum or units must be rejected rather than guessed.

The manifest's `grid.bounds` must agree with the COG geographic bounds within the declared pixel-size tolerance. A future shared JSON Schema and offline producer/consumer fixtures should pin this contract before it is declared stable.


## Producer status

A reference producer and shared validation are implemented in the Python
layer (`python/capillary/terrain.py`: `terrain_manifest`,
`validate_terrain_manifest`) with unit tests in
`tests/test_terrain_manifest.py`, verified end to end against the MapBlood
consumer with a local DEM GeoTIFF. A Blood CLI producer is future work;
the contract remains proposed until both sides ship it.
