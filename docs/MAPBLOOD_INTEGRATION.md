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
