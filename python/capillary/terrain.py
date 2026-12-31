"""CapillaryTerrain v1 manifest producer and shared validation.

Capillary is infrastructure: it exports elevation data plus this manifest;
display clients (MapBlood) consume it. The manifest contract is defined in
``schemas/capillary-terrain-v1.schema.json`` and ``docs/MAPBLOOD_INTEGRATION.md``.

This producer lives in the Python layer for now; a Blood CLI equivalent is
future work and is not claimed here. Validation mirrors the MapBlood
consumer rules (including bounds ordering, which JSON Schema cannot express).
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence


class TerrainManifestError(ValueError):
    """A CapillaryTerrain manifest failed validation."""


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(value)


def validate_terrain_manifest(manifest: Mapping[str, Any]) -> dict:
    """Validate a CapillaryTerrain v1 manifest; return it as a plain dict.

    Raises TerrainManifestError with a specific reason on any violation.
    """
    if not isinstance(manifest, Mapping):
        raise TerrainManifestError("manifest must be a JSON object")
    if manifest.get("type") != "CapillaryTerrain" \
            or manifest.get("schemaVersion") != "1.0.0":
        raise TerrainManifestError(
            "unsupported CapillaryTerrain type or schemaVersion")
    asset = manifest.get("asset") or {}
    href = asset.get("href")
    if not isinstance(href, str) or not href.strip() \
            or asset.get("role") != "elevation" \
            or not str(asset.get("mediaType", "")).lower().startswith("image/tiff"):
        raise TerrainManifestError(
            "asset must provide href, GeoTIFF mediaType and elevation role")
    grid = manifest.get("grid") or {}
    bounds = grid.get("bounds")
    if grid.get("crs") != "EPSG:4326" or not isinstance(bounds, Sequence) \
            or isinstance(bounds, (str, bytes)) or len(bounds) != 4 \
            or not all(_is_number(v) for v in bounds) \
            or not (-180 <= bounds[0] < bounds[2] <= 180) \
            or not (-90 <= bounds[1] < bounds[3] <= 90):
        raise TerrainManifestError(
            "grid requires EPSG:4326 and ordered bounds "
            "[west, south, east, north] within lon/lat range")
    elevation = manifest.get("elevation") or {}
    for field in ("units", "verticalDatum"):
        value = elevation.get(field)
        if not isinstance(value, str) or not value.strip():
            raise TerrainManifestError(
                f"elevation must declare {field}")
    nodata = elevation.get("nodata")
    if nodata is not None and not _is_number(nodata):
        raise TerrainManifestError("elevation nodata must be numeric or null")
    scale = elevation.get("scale", 1)
    if not _is_number(scale) or scale == 0:
        raise TerrainManifestError("elevation scale must be finite and non-zero")
    offset = elevation.get("offset", 0)
    if not _is_number(offset):
        raise TerrainManifestError("elevation offset must be finite")
    provenance = manifest.get("provenance") or {}
    for field in ("producer", "operation"):
        value = provenance.get(field)
        if not isinstance(value, str) or not value.strip():
            raise TerrainManifestError(
                f"provenance requires {field}")
    return dict(manifest)


def terrain_manifest(
    href: str,
    bounds: Sequence[float],
    *,
    units: str = "m",
    vertical_datum: str = "EGM96",
    nodata: float | None = None,
    scale: float = 1.0,
    offset: float = 0.0,
    operation: str = "terrain-export",
    created_at: str | None = None,
) -> dict:
    """Build and validate a CapillaryTerrain v1 manifest for a DEM asset.

    ``bounds`` is [west, south, east, north] in EPSG:4326 degrees and must
    match the GeoTIFF asset bounds (the consumer checks this). ``nodata``,
    ``scale`` and ``offset`` are always emitted explicitly so the contract
    is unambiguous.
    """
    manifest = {
        "type": "CapillaryTerrain",
        "schemaVersion": "1.0.0",
        "asset": {
            "href": href,
            "mediaType": "image/tiff; application=geotiff; "
                         "profile=cloud-optimized",
            "role": "elevation",
        },
        "grid": {"crs": "EPSG:4326", "bounds": [float(v) for v in bounds]},
        "elevation": {
            "units": units,
            "verticalDatum": vertical_datum,
            "nodata": nodata,
            "scale": scale,
            "offset": offset,
        },
        "provenance": {
            "producer": "Capillary",
            "operation": operation,
            "createdAt": created_at or datetime.now(timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    }
    return validate_terrain_manifest(manifest)
