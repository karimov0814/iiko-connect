import unittest
from src.matching import match,read_catalog
from src.importer import parse
class MatchingTests(unittest.TestCase):
    def run_match(self, article='001', unit='шт', catalog=None):
        return match({'products':[dict(article=article,name='A',unit=unit,errors=[])]},catalog or [dict(article='001',unit='шт',name='A')])['rows'][0]['status']
    def test_exact(self):self.assertEqual(self.run_match(),'matched')
    def test_zeros_preserved(self):self.assertEqual(self.run_match(article='1'),'not_found')
    def test_units(self):self.assertEqual(self.run_match(unit='кг'),'unit_review')
    def test_missing_units(self):self.assertEqual(self.run_match(unit=''),'unit_review')
    def test_duplicate(self):self.assertEqual(self.run_match(catalog=[dict(article='001'),dict(article='001')]),'ambiguous')
    def test_bad_catalog(self):
        with self.assertRaises(ValueError):read_catalog(parse(b'code;name\n001;'),dict(article=0,name=1),2)
