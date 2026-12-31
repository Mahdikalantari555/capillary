"""Producer/validation tests for CapillaryTerrain v1 (run: python3 -m unittest)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from capillary.terrain import (  # noqa: E402
    TerrainManifestError, terrain_manifest, validate_terrain_manifest)

ROOT = Path(__file__).resolve().parents[1]


class TerrainManifestTest(unittest.TestCase):
    def test_producer_emits_explicit_contract(self):
        m = terrain_manifest("./dem.tif", [-123.2, 37.1, -122.9, 37.5],
                             nodata=-9999)
        self.assertEqual(m["type"], "CapillaryTerrain")
        self.assertEqual(m["elevation"]["scale"], 1.0)
        self.assertEqual(m["elevation"]["offset"], 0.0)
        self.assertEqual(m["provenance"]["producer"], "Capillary")

    def test_fixture_validates(self):
        fixture = json.loads(
            (ROOT / "tests/fixtures/capillary-terrain-v1.json").read_text())
        validate_terrain_manifest(fixture)

    def test_schema_validates_producer_output(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        schema = json.loads(
            (ROOT / "schemas/capillary-terrain-v1.schema.json").read_text())
        jsonschema.validate(
            terrain_manifest("./dem.tif", [44, 29, 52, 37], nodata=-9999),
            schema)

    def test_rejects_unordered_bounds(self):
        with self.assertRaises(TerrainManifestError):
            terrain_manifest("./dem.tif", [52, 29, 44, 37])

    def test_rejects_missing_vertical_datum(self):
        m = terrain_manifest("./dem.tif", [44, 29, 52, 37])
        m["elevation"]["verticalDatum"] = ""
        with self.assertRaises(TerrainManifestError):
            validate_terrain_manifest(m)

    def test_rejects_zero_scale_and_wrong_crs(self):
        with self.assertRaises(TerrainManifestError):
            terrain_manifest("./dem.tif", [44, 29, 52, 37], scale=0)
        m = terrain_manifest("./dem.tif", [44, 29, 52, 37])
        m["grid"]["crs"] = "EPSG:3857"
        with self.assertRaises(TerrainManifestError):
            validate_terrain_manifest(m)


if __name__ == "__main__":
    unittest.main()
