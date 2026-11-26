import importlib.util
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'build.py'
spec = importlib.util.spec_from_file_location('guide_work_test', SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class WorkItemsTests(unittest.TestCase):
    def test_nested_plain_group(self):
        _, markup = module.render_block({'work': {
            'title': 'Sample', 'items': [{'p': 'Data'}, {'table': {'head': ['x'], 'rows': [['2']]}}],
            'keep_together': True, 'plain': True,
        }}, module.Math("#000000"), SOURCE.parent)
        self.assertIn('work work-keep work-plain', markup)
        self.assertIn('<p>Data</p>', markup)
        self.assertIn('<table', markup)

    def test_existing_steps_unchanged(self):
        _, markup = module.render_block({'work': {'steps': ['Calculate']}}, module.Math("#000000"), SOURCE.parent)
        self.assertIn('<div class="work">', markup)
        self.assertIn('<span class="cont">Calculate</span>', markup)

    def test_items_cannot_mix_steps(self):
        with self.assertRaises(SystemExit):
            module.render_block({'work': {'items': [], 'steps': ['x']}}, module.Math("#000000"), SOURCE.parent)

if __name__ == '__main__':
    unittest.main()

