from pathlib import Path
import importlib.util, unittest
P=Path(__file__).resolve().parents[1]/'build.py'
spec=importlib.util.spec_from_file_location('guide_build',P); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class FakeMath:
 def placeholder(self, tex, display=False): return '<svg>equation</svg>'
class FormulaWhereTests(unittest.TestCase):
 def test_default_and_opt_in(self):
  _,normal=m.render_block({'math':'x=1'},FakeMath(),P.parent)
  self.assertIn('eq-center',normal);self.assertNotIn('formula-where',normal)
  _,paired=m.render_block({'math':{'tex':'x=1','align':'left','where':['x: value'],'where_position':'below'}},FakeMath(),P.parent)
  self.assertIn('eq-left',paired);self.assertIn('formula-where-below',paired);self.assertIn('<strong>Where</strong>',paired);self.assertIn('x: value',paired)
 def test_invalid_settings(self):
  for field,value in [('align','bad'),('where',[]),('where_position','bad')]:
   val={'tex':'x=1','where':['x: value'],field:value}
   with self.assertRaises(SystemExit):m.render_block({'math':val},FakeMath(),P.parent)
if __name__=='__main__':unittest.main()
