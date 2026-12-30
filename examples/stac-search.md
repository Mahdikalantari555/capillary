# Find Sentinel-2 scenes with STAC, from the Capillary binary

Capillary's STAC core is pure: it builds the `/search` request body and
parses the ItemCollection response. Fetching is your declared capability
— here `curl` does it — so the same code runs in a CLI, a WASM module,
or an agent harness with its own HTTP effect.

```bash
# 1. Build the search body (collection, bbox WGS84, datetime, max cloud %)
capillary stac-body sentinel-2-l2a 12.35 41.8 12.6 41.99 \
  2026-06-01T00:00:00Z 2026-06-30T23:59:59Z 20 2 > body.json

# 2. POST it to any STAC API catalogue (Earth Search shown; Planetary
#    Computer and Copernicus Data Space speak the same protocol)
curl -sS --compressed -X POST -H 'Content-Type: application/json' \
  --data @body.json https://earth-search.aws.element84.com/v1/search \
  > response.json

# 3. Parse the response into typed items
capillary stac-items response.json
# {"items":[{"id":"S2B_33TTG_20260628_0_L2A","collection":"sentinel-2-l2a",
#  "datetime":"2026-06-28T10:09:09.798000Z","cloud_cover":0.002445,
#  "assets":38}, ...],"next":"https://earth-search.aws.element84.com/v1/search"}
```

In Blood, the same flow is three calls:

```blood
let q = stac.query("sentinel-2-l2a")
q.bbox = [12.35, 41.8, 12.6, 41.99]
q.datetime_start = "2026-06-01T00:00:00Z"
q.datetime_end = "2026-06-30T23:59:59Z"
q.max_cloud_cover = .Some(20.0)
let body = stac.search_body(q)
// POST body with your HTTP capability, then:
let items = stac.parse_items(response_text)
let red = stac.find_asset(items[0].clone(), "red")
```

Notes:

- `cloud_cover` is `eo:cloud_cover` percent; `-1` means the item does
  not carry it. Unknown is explicit, never a silent zero.
- Asset keys are catalogue-specific (`red`/`nir` on Earth Search,
  `B04`/`B08` on Planetary Computer). Inspect `item.assets`.
- `next_link(response)` returns the pagination href, `""` on the last
  page. Pagination is explicit, never a hidden loop.
- Verified 2026-12-30 against a live Earth Search response: parsed
  id/collection/datetime/cloud/assets matched Python `json` exactly.
