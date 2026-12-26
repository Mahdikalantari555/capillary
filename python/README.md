# capillary-geo

Python API for [Capillary](https://github.com/Mahdikalantari555/capillary),
the geospatial core written in Blood: GeoTIFF reading, spectral indices with
explicit validity, and zonal statistics in one small binary with no GDAL,
PROJ, or GEOS runtime.

```python
import capillary

capillary.info("nir08.tif")
capillary.ndvi("nir08.tif", "red.tif")
capillary.ndvi_zonal("nir08.tif", "red.tif", "zones.geojson")
```

The binary is found via `$CAPILLARY_BIN`, a bundled copy, or `PATH`.
Download binaries from the Capillary GitHub releases.
