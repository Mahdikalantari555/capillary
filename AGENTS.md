# AGENTS.md — implementing Capillary

You are implementing Capillary from this specification. Read README.md,
docs/SPEC.md, docs/ARCHITECTURE.md, docs/API.md and docs/ROADMAP.md before
writing code. Work milestone by milestone; do not skip ahead.

## Rules

1. **Blood only for the library and CLI.** Python appears only in oracle
   tests and benchmarks, never as a runtime dependency.
2. **Compose the ecosystem, do not fork it.** Depend on blood-geo
   (`geo`, `geoio`, `pmtiles`) and geo-blood kernels where they meet the
   spec. Capillary's own code is the unified data model, EO semantics,
   execution engine and missing layers. Gaps are fixed upstream by PR with
   tests, never by quiet forks.
3. **Every numeric result is oracle-checked.** Compare against
   Rasterio/GDAL, NumPy or xarray on real Sentinel-2 data (see
   docs/TESTING.md). A feature without an oracle test is not done.
4. **Invalid data is explicit.** Nodata, masked and out-of-domain pixels
   must never silently become 0 or NaN in statistics. Follow the validity
   model in docs/ARCHITECTURE.md.
5. **Effects are declared.** No hidden file, network or clock access.
   Public functions declare `needs`/`fails` honestly.
6. **Small, verified steps.** After each change run `blood check`,
   `blood test` and `blood lint`. Commit per milestone with the acceptance
   criteria from docs/ROADMAP.md checked off in the commit message or PR.
7. **Pin the Blood toolchain** in `workspace.blood` and record the version
   in every benchmark result. Blood is pre-alpha; expect breaking changes
   and adapt deliberately, noting them in CHANGELOG.md.
8. **No silent scope growth.** Non-goals in docs/SPEC.md stay out unless
   the maintainer approves. Prefer deleting code to adding abstraction.
9. **Documentation is part of the deliverable.** Every public function gets
   a doc comment with an example. Update docs/API.md when the API changes.
10. **Benchmark honestly.** Report method, machine, caveats and binary size
    with every number, as in blood-ndvi-bench. Never claim general
    superiority from one kernel.

## Definition of done for a milestone

- All acceptance criteria in docs/ROADMAP.md pass.
- `blood check`, `blood test`, `blood lint` are clean.
- Oracle tests for new numeric behaviour exist and pass.
- README example still compiles and runs.
- CHANGELOG.md entry added.
