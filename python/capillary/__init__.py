"""Capillary for Python: a thin, typed wrapper around the Capillary binary.

The geospatial core is written in Blood and ships as one small binary with no
runtime dependencies. This package hides the subprocess: you call functions,
you get dataclasses back. The binary is found via $CAPILLARY_BIN, then a
bundled copy next to this package, then PATH.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


class CapillaryError(RuntimeError):
    """Capillary failed; the message carries its typed error output."""


def _binary() -> str:
    env = os.environ.get("CAPILLARY_BIN")
    if env:
        return env
    bundled = Path(__file__).with_name("capillary-bin")
    if bundled.exists():
        return str(bundled)
    found = shutil.which("capillary")
    if found:
        return found
    raise CapillaryError(
        "Capillary binary not found. Set CAPILLARY_BIN, put `capillary` on "
        "PATH, or install a wheel that bundles it."
    )


def _run(*args: str) -> dict:
    proc = subprocess.run(
        [_binary(), *args], capture_output=True, text=True, check=False
    )
    if proc.returncode != 0:
        raise CapillaryError(proc.stderr.strip() or proc.stdout.strip())
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise CapillaryError(f"unexpected Capillary output: {proc.stdout!r}") from exc


@dataclass(frozen=True)
class RasterInfo:
    width: int
    height: int
    bands: int
    epsg: int | None
    raw: dict


@dataclass(frozen=True)
class IndexStats:
    mean: float
    valid: int
    total: int
    valid_fraction: float
    raw: dict


@dataclass(frozen=True)
class ZonalResult:
    zones: int
    checksum: float
    raw: dict


def info(path: str | Path) -> RasterInfo:
    """Raster metadata: size, band count, CRS."""
    data = _run("info", str(path))
    return RasterInfo(
        width=int(data.get("width", 0)),
        height=int(data.get("height", 0)),
        bands=int(data.get("bands", 1)),
        epsg=data.get("epsg"),
        raw=data,
    )


def ndvi(nir: str | Path, red: str | Path) -> IndexStats:
    """NDVI statistics with explicit validity accounting."""
    data = _run("ndvi", str(nir), str(red))
    valid = int(data.get("valid", 0))
    total = int(data.get("total", valid))
    return IndexStats(
        mean=float(data.get("mean", 0.0)),
        valid=valid,
        total=total,
        valid_fraction=(valid / total if total else 0.0),
        raw=data,
    )


def ndvi_zonal(nir: str | Path, red: str | Path, zones: str | Path) -> ZonalResult:
    """Decode two bands, compute NDVI, zonal mean per polygon zone."""
    data = _run("ndvi-zonal", str(nir), str(red), str(zones))
    return ZonalResult(
        zones=int(data.get("zones", 0)),
        checksum=float(data.get("checksum", 0.0)),
        raw=data,
    )


from .terrain import (  # noqa: E402
    TerrainManifestError, terrain_manifest, validate_terrain_manifest)

__all__ = ["CapillaryError", "RasterInfo", "IndexStats", "ZonalResult",
           "info", "ndvi", "ndvi_zonal", "TerrainManifestError",
           "terrain_manifest", "validate_terrain_manifest"]
