import json
import unittest
from pathlib import Path

from scripts import smoothness_v5 as sv5

ROOT = Path(__file__).resolve().parents[1]


class TestV50SmoothnessAndAssets(unittest.TestCase):
    def test_v50_docs_and_scripts_exist(self):
        required = [
            "references/V50_ASSETS_AND_SMOOTHNESS_CONSTITUTION.md",
            "references/DRIVE_ASSET_INDEX_LINKS.json",
            "scripts/smoothness_v5.py",
            "scripts/smoothness_v5.ts",
            "scripts/render_arabic_harfbuzz.py",
            "scripts/blender_hero_asset.py",
            "scripts/qa_contact_sheet.py",
        ]
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"Missing {rel}")

    def test_manifest_is_v5(self):
        manifest = json.loads((ROOT / "SYSTEM_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["version"].startswith("5."))
        self.assertIn("v5_0_upgrades", manifest)

    def test_easing_and_tactile_press_curves(self):
        self.assertAlmostEqual(sv5.expo_out(0.0), 0.0, places=4)
        self.assertAlmostEqual(sv5.expo_out(1.0), 1.0, places=4)
        self.assertGreater(sv5.expo_out(0.2), 0.6)  # fast exponential launch

        self.assertAlmostEqual(sv5.silk_in_out(0.0), 0.0, places=4)
        self.assertAlmostEqual(sv5.silk_in_out(0.5), 0.5, places=2)
        self.assertAlmostEqual(sv5.silk_in_out(1.0), 1.0, places=4)

        self.assertAlmostEqual(sv5.tactile_press(0.0), 1.0, places=4)
        self.assertAlmostEqual(sv5.tactile_press(0.28), 0.93, places=2)
        self.assertAlmostEqual(sv5.tactile_press(0.68), 1.01, places=2)
        self.assertAlmostEqual(sv5.tactile_press(1.0), 1.0, places=4)

    def test_spring_stagger_overlap_and_determinism(self):
        self.assertAlmostEqual(sv5.spring_v5(0.0), 0.0, places=4)
        self.assertGreater(sv5.spring_v5(0.5), 0.95)
        self.assertEqual([sv5.stagger_offset(i, 30) for i in range(4)], [0, 2, 4, 5])
        self.assertEqual([sv5.stagger_offset(i, 60) for i in range(4)], [0, 4, 8, 10])
        self.assertEqual(sv5.overlap_frames(100, 0.70), 70)
        self.assertEqual(sv5.overlap_frames(100, 0.10), 65)  # clamped to 65%
        self.assertEqual(sv5.overlap_frames(100, 0.99), 75)  # clamped to 75%

        dx, dy = sv5.camera_mouse_coupling(1.25, depth=1.0)
        self.assertLessEqual(abs(dx), 22.0 + 1e-6)
        self.assertLessEqual(abs(dy), 22.0 + 1e-6)

        a = sv5.deterministic_unit("fikra-v5", 42)
        b = sv5.deterministic_unit("fikra-v5", 42)
        self.assertEqual(a, b)
        self.assertTrue(0.0 <= a < 1.0)

        scale = sv5.breathing_scale(2.1)
        self.assertTrue(1.0 <= scale <= 1.02 + 1e-6)


if __name__ == "__main__":
    unittest.main()
