#!/usr/bin/env python3
"""Build tiny public-data fixtures for Capillary tests.

Downloads small windows (about 16x16 Sentinel-2 pixels) over a public AOI
near Isfahan, Iran from Earth Search STAC (Sentinel-2 L2A, Landsat C2 L2,
Copernicus DEM, ESA WorldCover) and writes seeded random vector fixtures.
No private/farm data is used. Requires rasterio; network access required.
"""
import hashlib, json, random, urllib.request
from pathlib import Path

AOI = [51.6695, 32.6495, 51.6705, 32.6505]  # ~90 m box, public location
OUT = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "tiny-aoi"
STAC = "https://earth-search.aws.element84.com/v1/search"

def search(collection, dt=None):
    body = {"collections": [collection], "bbox": AOI, "limit": 20}
    if dt: body["datetime"] = dt
    req = urllib.request.Request(STAC, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)["features"]

def clip(url, name):
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.warp import transform_bounds
    with rasterio.open(url) as ds:
        b = transform_bounds("EPSG:4326", ds.crs, *AOI)
        win = from_bounds(*b, ds.transform).round_offsets().round_lengths()
        data = ds.read(1, window=win)
        profile = ds.profile.copy()
        profile.update(width=data.shape[1], height=data.shape[0], count=1,
                       transform=ds.window_transform(win), compress="zstd",
                       predictor=2 if data.dtype.kind in "iu" else 3, tiled=False)
        path = OUT / name
        with rasterio.open(path, "w", **profile) as dst:
            dst.write(data, 1)
        return {"file": name, "shape": list(data.shape), "dtype": str(data.dtype),
                "crs": str(ds.crs), "min": float(data.min()), "max": float(data.max()),
                "mean": float(data.mean())}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"aoi_lonlat": AOI, "source": "Earth Search STAC", "rasters": []}
    jobs = [("sentinel-2-l2a", "2024-06-01T00:00:00Z/2024-09-30T23:59:59Z",
             {"blue": "s2_blue.tif", "green": "s2_green.tif", "red": "s2_red.tif",
              "nir": "s2_nir08.tif", "scl": "s2_scl.tif"}),
            ("landsat-c2-l2", "2024-06-01T00:00:00Z/2024-09-30T23:59:59Z",
             {"red": "landsat_red.tif", "nir08": "landsat_nir08.tif"}),
            ("cop-dem-glo-30", None, {"data": "dem.tif"}),
            ("esa-worldcover", None, {"map": "worldcover.tif"})]
    for coll, dt, assets in jobs:
        feats = search(coll, dt)
        if not feats: continue
        f = min(feats, key=lambda x: x["properties"].get("eo:cloud_cover", 100))
        for asset, name in assets.items():
            if asset in f["assets"]:
                try:
                    info = clip(f["assets"][asset]["href"], name)
                except Exception as e:  # e.g. Landsat requester-pays bucket
                    meta.setdefault("skipped", []).append(
                        {"collection": coll, "asset": asset, "error": str(e)[:200]})
                    continue
                info.update(collection=coll, item=f["id"], asset=asset)
                meta["rasters"].append(info)
    # Seeded random vector fixtures inside the AOI (not real parcels).
    rng = random.Random(20261226)
    feats = []
    for i in range(6):
        cx, cy = rng.uniform(AOI[0]+0.0002, AOI[2]-0.0002), rng.uniform(AOI[1]+0.0002, AOI[3]-0.0002)
        w, h = rng.uniform(0.0001, 0.0003), rng.uniform(0.0001, 0.0003)
        ring = [[cx-w, cy-h], [cx+w, cy-h], [cx+w, cy+h], [cx-w, cy+h], [cx-w, cy-h]]
        feats.append({"type": "Feature", "properties": {"id": i+1, "kind": "random_zone"},
                      "geometry": {"type": "Polygon", "coordinates": [ring]}})
    (OUT / "zones.geojson").write_text(json.dumps(
        {"type": "FeatureCollection", "features": feats}, indent=2))
    for p in sorted(OUT.glob("*.tif")):
        meta.setdefault("sha256", {})[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))

if __name__ == "__main__":
    main()
