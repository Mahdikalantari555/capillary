# Contributing to Capillary

Capillary aims to be the geospatial infrastructure layer for Blood:
raster, vector, CRS, formats and Earth-observation semantics in one
independent, dependency-free core.

## Principles

1. **No silent wrong answers.** Invalid pixels, unsupported features
   and unknown CRS values are typed errors or explicit validity,
   never zeros, NaNs or guesses.
2. **No external geospatial dependency in the core.** No GDAL, PROJ,
   GEOS, SQLite or Arrow at runtime. Format codecs and CRS math are
   implemented here and oracle-tested against those tools.
3. **Oracle tests for every numeric claim.** New format or kernel
   code ships with a test against GDAL/Rasterio, pyarrow, Shapely or
   PROJ output, recorded in the test or fixture metadata.
4. **Small verified steps.** `blood check`, `blood test` and
   `blood lint pkg` must pass. Pin the Blood toolchain version in
   `workspace.blood`; record it in benchmark reports.
5. **Fixtures are public and tiny.** Never commit private, farm or
   personal data. Fixtures are a few pixels, seeded random vectors,
   or public scenes with provenance in `meta.json`. Regenerate with
   `tools/make_fixtures.py`.
6. **Effects are declared.** Public functions state capabilities and
   typed failures. Pure packages must stay pure (WASM-friendly).

## Workflow

- Open an issue describing the gap before large format work.
- One package per change where possible; commit locally in small
  verified steps.
- Benchmarks report method, machine, Blood version, binary size and
  caveats. No general superiority claims from one kernel.
- Documentation is part of the deliverable: update README status,
  CHANGELOG and ROADMAP in the same change.

## AI-assisted contributions

Disclose agent assistance in PR descriptions, e.g. "Built with help
from an AI agent, reviewed and published by me." The human author is
responsible for every line.
