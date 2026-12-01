import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pymupdf
import yaml


SKILL = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("guide_assembly_test", SKILL / "assemble.py")
assembler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assembler)


class ChapterAssemblyTests(unittest.TestCase):
    def test_chapters_render_as_one_guide_without_mode_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            chapters = []
            for name, title, colour in (
                ("memory", "Cache memory", "#345678"),
                ("control", "Control unit", "#876543"),
            ):
                chapter_dir = folder / "chapters" / name
                chapter_dir.mkdir(parents=True)
                (chapter_dir / "diagram.svg").write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30">'
                    f'<rect x="2" y="2" width="56" height="26" fill="{colour}"/></svg>',
                    encoding="utf-8",
                )
                chapter = chapter_dir / "chapter.yaml"
                chapter.write_text(yaml.safe_dump({"sections": [{
                    "title": title,
                    "items": [
                        {"h2": f"Understanding the {name} system"},
                        {"p": f"The {name} system coordinates its components."},
                        {"fig": {"file": "diagram.svg", "width": "30mm"}},
                    ],
                }]}), encoding="utf-8")
                chapters.append(str(chapter.relative_to(folder)))

            manifest = folder / "manifest.yaml"
            manifest.write_text(yaml.safe_dump({
                "meta": {"title": "Computer organisation"},
                "chapters": chapters,
            }), encoding="utf-8")
            source = folder / "guide.yaml"
            env = dict(os.environ, PYTHONIOENCODING="utf-8")
            subprocess.run(
                [sys.executable, str(SKILL / "assemble.py"), str(manifest), "-o", str(source)],
                capture_output=True, encoding="utf-8", env=env, check=True,
            )
            content = yaml.safe_load(source.read_text(encoding="utf-8"))
            self.assertEqual([s["title"] for s in content["sections"]],
                             ["Cache memory", "Control unit"])
            self.assertNotIn("mode", content)
            assets = [Path(s["items"][2]["fig"]["file"]) for s in content["sections"]]
            self.assertTrue(all(p.is_absolute() and p.exists() for p in assets))
            self.assertNotEqual(assets[0], assets[1])

            result = subprocess.run(
                [sys.executable, str(SKILL / "build.py"), str(source), "--keep"],
                capture_output=True, encoding="utf-8", env=env, check=True,
            )
            self.assertIn("checks passed", result.stdout)
            self.assertEqual(len(list((folder / "guide.build" / "figs").glob("*.svg"))), 2)
            self.assertEqual(list(folder.glob("*.pdf")), [source.with_suffix(".pdf")])
            with pymupdf.open(source.with_suffix(".pdf")) as pdf:
                self.assertIn("Contents", pdf[0].get_text())
                text = "\n".join(page.get_text() for page in list(pdf)[1:])
                self.assertLess(text.index("Cache memory"), text.index("Control unit"))
                self.assertIn("1.1", text)
                self.assertIn("2.1", text)
                links = pdf[0].get_links()
                self.assertGreaterEqual(len(links), 2)
                self.assertTrue(all(0 < link["page"] < len(pdf) for link in links))

    def test_removed_settings_are_rejected_in_content_and_manifests(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for key, value in (("mode", "full"), ("mode", "quick"),
                               ("type", "guide"), ("depth", "full")):
                with self.subTest(key=key, value=value):
                    source = folder / "legacy.json"
                    source.write_text(json.dumps({key: value, "sections": []}), encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(SKILL / "build.py"), str(source)],
                        capture_output=True, encoding="utf-8",
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("Delete mode/type/depth", result.stderr)
                    self.assertFalse(source.with_suffix(".pdf").exists())
                    manifest = folder / "manifest.yaml"
                    manifest.write_text(yaml.safe_dump({key: value, "chapters": ["chapter.yaml"]}),
                                        encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Delete mode/type/depth"):
                        assembler.assemble(manifest)

    def test_mode_flag_is_no_longer_accepted(self):
        result = subprocess.run(
            [sys.executable, str(SKILL / "build.py"), "--mode", "quick"],
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments: --mode", result.stderr)


if __name__ == "__main__":
    unittest.main()
