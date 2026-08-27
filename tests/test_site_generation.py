from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "resume_projects.json"
INDEX_PATH = ROOT / "index.html"


class PortfolioGenerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        subprocess.run([sys.executable, str(ROOT / "src" / "generate_site.py")], cwd=ROOT, check=True)
        cls.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        cls.html = INDEX_PATH.read_text(encoding="utf-8")

    def test_resume_projects_are_complete(self) -> None:
        self.assertEqual(len(self.data["projects"]), 5)
        required = {"山水智境", "云网数字人", "教学质量评估", "理化生实验评分", "智慧巡考"}
        names = "\n".join(project["name"] for project in self.data["projects"])
        for keyword in required:
            self.assertIn(keyword, names)

    def test_page_contains_text_images_and_video(self) -> None:
        self.assertIn("<video id=\"portfolio-video\"", self.html)
        self.assertIn('src="assets/demo.mp4"', self.html)
        self.assertNotIn('poster="assets/cloud-digital-human.png"', self.html)
        self.assertTrue((ROOT / "assets" / "demo.mp4").exists())
        self.assertIn("项目经验", self.html)
        self.assertGreaterEqual(self.html.count("<img src=\"assets/"), 5)
        for image_name in ["2.png", "3.jpg", "80.png", "kt.jpg", "00.png", "0.jpg", "cp1.png", "cp2.png", "xs0.png", "xs1.png"]:
            self.assertIn(f'src="assets/{image_name}"', self.html)
            self.assertTrue((ROOT / "assets" / image_name).exists())
        for project in self.data["projects"]:
            self.assertIn(project["name"], self.html)
            image_path = ROOT / "assets" / f"{project['id']}.png"
            self.assertTrue(image_path.exists(), image_path)
            self.assertGreater(image_path.stat().st_size, 10_000)

    def test_public_page_has_no_mojibake_or_full_private_contact(self) -> None:
        bad_tokens = ["鏁", "绀", "�"]
        for token in bad_tokens:
            self.assertNotIn(token, self.html)
        self.assertNotIn("18813299407@163.com", self.html)
        self.assertNotIn("18813299407", self.html)
        self.assertNotIn("深圳优卓教育科技有限公司", self.html)
        self.assertNotIn("优卓", self.html)


if __name__ == "__main__":
    unittest.main()
