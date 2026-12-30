# From STAC scenes to a cloud-masked temporal mean with the cube

The v0.3 cube is the time axis of the EO workflow: STAC search finds
the scenes, the caller reads one band (and the SCL band) per scene
onto a common grid, and `pkg/cube` takes it from there — validation,
SCL cloud masking, temporal reductions, per-date series. The cube is
pure: no I/O, no fetching. COG window reading is a later increment;
today the layers come from your reader (e.g. `pkg/geotiff` on
downloaded assets), already aligned to one grid. The cube refuses
layers that are not exactly aligned rather than resampling silently.

```blood
// 1. Scenes from STAC (see examples/stac-search.md for the fetch).
let items = stac.parse_items(response_text)

// 2. Per scene: read the band and SCL onto the common grid with your
//    reader, then mask clouds. Masking only removes: nodata stays
//    nodata, unknown SCL classes are masked, never assumed clear.
let dates: Vec<str> = Vec.with_capacity(items.len())
let layers: Vec<grid.Grid> = Vec.with_capacity(items.len())
for i in 0..items.len() {
    let band = read_band_on_grid(items[i].clone(), "red")   // your code
    let scl = read_band_on_grid(items[i].clone(), "scl")    // your code
    let masked = cube.apply_scl_mask(band, scl.values.view_of())
    if masked is .Ok(layer) {
        dates.push(items[i].datetime.clone())
        layers.push(layer)
    }
}

// 3. Build the cube. Dates must be unique and strictly increasing
//    (sort scenes first if the catalogue did not); every layer must
//    share shape, CRS and the exact same affine transform.
let built = cube.new(dates, layers)
if built is .Ok(c) {
    // 4. Temporal mean over clear observations only. A pixel cloudy
    //    on every date is .Masked, never a numeric zero.
    let mean = cube.temporal_mean(c)
    let counts = cube.valid_count(c)

    // 5. Per-date series. Fully cloudy dates are reported with
    //    mean .None and valid_fraction 0.0, never dropped.
    let series = cube.date_stats(c)
    if series is .Ok(rows) {
        for i in 0..rows.len() {
            // rows[i].date / .mean / .valid_count / .valid_fraction
        }
    }
}
```

Notes:

- One cube holds one band/variable. Build one cube per band, or
  reduce an index grid (e.g. NDVI per date) the same way.
- SCL clear classes are 2 (dark area), 4 (vegetation), 5 (not
  vegetated), 6 (water) and 7 (unclassified); 0, 1, 3, 8, 9, 10, 11
  and any unknown class are masked. The full table is documented in
  `pkg/cube/cube.blood`.
- Alignment is exact: a half-pixel shift between dates is a typed
  `TransformMismatch` error, not a silent mix of ground areas.
  Resample onto the common grid explicitly before building the cube.
- Verified against a NumPy oracle on a synthetic cube
  (`tools/oracle_cube.py`); no benchmark claim is made for this
  increment.
