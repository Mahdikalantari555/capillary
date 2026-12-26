# Benchmarks

## Method

Every benchmark reports: Blood version, machine, scene identity and size,
what is included (startup, I/O, decompression, compute), median and min
over at least 15 runs after warmups, binary size, and caveats. One kernel
never justifies a general claim. The reference style is
[blood-ndvi-bench](https://github.com/Mahdikalantari555/blood-ndvi-bench):
NDVI over 2,156,486 Sentinel-2 pixels, Blood 185 ms vs C 198 ms vs
Rust 241 ms vs Python/NumPy 1511 ms for 20 in-process passes, with the
caveats stated up front.

## Targets

| Workflow | Target |
|---|---|
| CLI startup (`capillary --version`) | < 10 ms |
| NDVI + stats, one Sentinel-2 scene pair, end to end | faster than rasterio+NumPy script, including interpreter startup |
| Zonal time series, 96 dates × ~490 fields | minutes → seconds class; report exact numbers |
| Binary size, CLI | < 5 MB stripped |
| Memory | bounded by configured budget, verified on oversized scene |

Targets are hypotheses to test, not marketing. Misses are reported with
the same prominence as wins, with analysis.

## Comparisons

Always compare against the honest baseline a user would otherwise run:
a rasterio/NumPy/xarray script doing the same work with the same outputs,
including its startup cost, and also report compute-only numbers so both
views are visible.
