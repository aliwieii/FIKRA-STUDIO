import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestV51Ultimate(unittest.TestCase):
    def test_v51_files_exist(self):
        required = [
            "MUSE_V51_DIRECTOR_MANUAL.md",
            "specs/FIKRA_SCENE_BLUEPRINT_SCHEMA.json",
            "catalog/FIKRA_VAULT_DEEP_INDEX.json",
            "catalog/FIKRA_VAULT_GUIDE.md",
            "templates/gsap_bezier_morph/bezier_paths.js",
            "templates/gsap_bezier_morph/index.html",
            "scripts/fikra_align_voice.py",
            "scripts/fikra_check_pace.py",
            "scripts/fikra_check_mix.py",
            "scripts/fikra_vault_deep_indexer.py",
            "scripts/fikra_visual_qa_inspector.py",
            "scripts/fikra_render_gsap.py",
            "scripts/fikra_director_prompt_builder.py",
        ]
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"Missing {rel}")

    def test_vault_deep_index_has_required_fields(self):
        data = json.loads((ROOT / "catalog/FIKRA_VAULT_DEEP_INDEX.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(data["total_indexed"], 6500)
        sample = data["entries"][0]
        for k in (
            "file_name",
            "folder_path",
            "media_type",
            "visual_description_ar",
            "how_to_use",
            "best_use_cases",
            "forbidden_uses",
            "channel_safety",
        ):
            self.assertIn(k, sample)

    def test_director_prompt_generates_500_plus_lines(self):
        from scripts.fikra_director_prompt_builder import build_director_prompt

        txt = build_director_prompt(
            title="اختبار V5.1",
            topic="اختبار توليد برومبت إخراجي تفصيلي",
            duration_s=16.0,
            fps=60,
            vault_path=ROOT / "catalog/FIKRA_VAULT_DEEP_INDEX.json",
        )
        self.assertGreaterEqual(len(txt.splitlines()), 500)


if __name__ == "__main__":
    unittest.main()
