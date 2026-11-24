import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL))

spec = importlib.util.spec_from_file_location("guide_build", SKILL / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="300" viewBox="0 0 600 300">'

class FigureLayoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def svg(self, name, body):
        path = self.base / name
        path.write_text(HEAD + body + "</svg>", encoding="utf-8")
        return path

    def findings(self, *figures):
        return build.check_figures([{"path": p, "width": 100.0} for p in figures])

    def messages(self, finding):
        return " ".join(finding["errors"] + finding["warnings"]).lower()

    def test_separate_labels_pass(self):
        path = self.svg("clean.svg", '<text x="20" y="40" font-size="14">Alpha</text>'
                                    '<text x="20" y="90" font-size="14">Beta</text>')
        finding, = self.findings(path)
        self.assertEqual(finding["errors"], [])
        self.assertEqual(finding["warnings"], [])

    def test_overlapping_labels_are_an_error(self):
        path = self.svg("overlap.svg", '<text x="20" y="40" font-size="14">Alpha</text>'
                                       '<text x="22" y="42" font-size="14">Beta</text>')
        finding, = self.findings(path)
        self.assertIn("labels overlap", self.messages(finding))

    def test_text_outside_the_viewbox_is_reported(self):
        path = self.svg("clipped.svg",
                        '<text x="560" y="40" font-size="14">Right edge label</text>')
        finding, = self.findings(path)
        self.assertIn("missing from the render", self.messages(finding))

    def test_illegibly_small_text_is_an_error(self):
        path = self.svg("tiny.svg", '<text x="20" y="40" font-size="12">Tiny</text>')
        path.write_text(path.read_text(encoding="utf-8").replace(
            'width="600" height="300" viewBox="0 0 600 300"',
            'width="1400" height="700" viewBox="0 0 1400 700"'), encoding="utf-8")
        finding, = self.findings(path)
        self.assertIn("unreadable", self.messages(finding))

    def test_label_crossed_by_a_line_is_a_warning(self):
        path = self.svg("cross.svg", '<line x1="0" y1="60" x2="600" y2="60" stroke="#000"/>'
                                     '<text x="100" y="64" font-size="14">Crossed</text>')
        finding, = self.findings(path)
        self.assertIn("crossed by a line", self.messages(finding))

    def test_contact_sheet_is_one_readable_image(self):
        first = self.svg("one.svg", '<text x="20" y="40" font-size="14">One</text>')
        second = self.svg("two.svg", '<text x="20" y="40" font-size="14">Two</text>')
        figures = [{"path": first, "width": 100.0}, {"path": second, "width": 100.0}]
        sheets = build.write_contact_sheet(figures, [], self.base / "sheet")
        self.assertEqual([p.name for p in sheets], ["sheet.png"])
        self.assertGreater(sheets[0].stat().st_size, 1000)

    def test_missing_viewbox_and_dimensions_are_reported(self):
        path = self.base / "bare.svg"
        path.write_text('<svg xmlns="http://www.w3.org/2000/svg">'
                        '<text x="20" y="40">Alpha</text></svg>', encoding="utf-8")
        finding, = self.findings(path)
        self.assertIn("viewbox", self.messages(finding))

if __name__ == "__main__":
    unittest.main()
