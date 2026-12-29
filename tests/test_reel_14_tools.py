import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG_PATH = ROOT / "catalog" / "REEL_14_TOOLS_REGISTRY.json"
INV_PATH = ROOT / "catalog" / "REEL_14_TOOLS_DEEP_INVENTORY.json"
MANIFEST_PATH = ROOT / "SYSTEM_MANIFEST.json"
ROUTER = ROOT / "scripts" / "fikra_tools_router.py"


class TestReel14ToolsIntegration(unittest.TestCase):
    def setUp(self):
        self.reg = json.loads(REG_PATH.read_text(encoding="utf-8"))
        self.inv = json.loads(INV_PATH.read_text(encoding="utf-8"))
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_exact_14_tools_and_manifest_consistency(self):
        self.assertEqual(self.reg["total_tools"], 14)
        self.assertEqual(len(self.reg["tools"]), 14)
        self.assertEqual(len(self.inv["deep_contents"]), 14)
        m_blk = self.manifest["reel_14_tools_integration"]
        self.assertEqual(m_blk["counts"]["tools"], 14)
        self.assertEqual(m_blk["counts"]["shotcraft_cards"], self.inv["deep_contents"]["07_video-shotcraft"]["total_shot_cards"])
        self.assertEqual(m_blk["counts"]["openmotion_safe_skills"], self.inv["deep_contents"]["08_openmotion"]["safe_skills_count"])
        self.assertEqual(m_blk["counts"]["openmontage_safe_skills"], len(self.inv["deep_contents"]["14_openmontage"]["safe_skills"]))

    def test_all_9_modes_routed(self):
        expected_modes = set(self.manifest["modes"])
        self.assertEqual(set(self.inv["mode_routing"].keys()), expected_modes)
        for mode, dirs in self.inv["mode_routing"].items():
            self.assertTrue(len(dirs) >= 1, f"Mode {mode} has no mapped tools")
            for d in dirs:
                self.assertIn(d, self.inv["deep_contents"])

    def test_safety_guardrails_enforced(self):
        g = self.inv["fikra_global_guardrails"]
        self.assertTrue(g["zero_music"])
        self.assertTrue(g["zero_nasheed"])
        self.assertEqual(g["quran_digital_silence_db"], -91)
        self.assertIn("14_openmontage", g["agpl_isolation_required"])
        self.assertIn("04_anything-to-notebooklm", g["paywall_bypass_forbidden"])
        self.assertIn("--music", g["forbidden_flags"])
        # Ensure fish-audio-tts is NOT falsely flagged as music
        opm = self.inv["deep_contents"]["14_openmontage"]
        self.assertNotIn("fish-audio-tts", opm["music_excluded_skills"])
        self.assertIn("acestep", opm["music_excluded_skills"])

    def test_router_cli_commands(self):
        for args in [
            ["--summary"],
            ["--mode", "STICKMAN_COMEDY_MODE"],
            ["--search", "transition"],
            ["--verify-local"],
        ]:
            out = subprocess.check_output([sys.executable, str(ROUTER), *args], text=True)
            data = json.loads(out)
            self.assertIsInstance(data, dict)

    def test_required_integration_files_exist(self):
        for rel in [
            "01_SYSTEM_CORE/TOOLS_14_ROUTING_MAP.md",
            "references/IKHTIAR_DHAKI_14_TOOLS_AUDIT.md",
            "references/MUSE_CODE_14_TOOLS_PROMPT.md",
            "scripts/install_14_tools.sh",
            "scripts/fikra_tools_router.py",
        ]:
            self.assertTrue((ROOT / rel).exists(), f"Missing {rel}")


if __name__ == "__main__":
    unittest.main()
