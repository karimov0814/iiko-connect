import unittest
from src.importer import parse, validate
class ImportTests(unittest.TestCase):
    def test_formats(self):
        for sep in [';', ',', '\t', '|']:
            for encoding in ['utf-8-sig', 'utf-16', 'cp1251']:
                text=sep.join(['article','name','qty'])+'\n'+sep.join(['001','Молоко','0'])
                p=parse(text.encode(encoding))
                r=validate(p,{'article':0,'name':1,'quantity':2},2)
                self.assertTrue(r['valid']);self.assertEqual(r['products'][0]['article'],'001')
    def test_multiline(self):
        p=parse(b'a;name;qty\n001;"hello\nworld";2\n')
        self.assertEqual(len(p['rows']),2)
        self.assertEqual(p['rows'][1]['cells'][1],'hello\nworld')
    def test_invalid(self):
        for amount in ['', '-1', 'NaN', 'Infinity', '1,000', '=1+1']:
            p=parse(('a;q\n001;'+amount).encode(),delimiter=';')
            self.assertFalse(validate(p,{'article':0,'quantity':1},2)['valid'])
    def test_decimal_duplicate(self):
        p=parse(b'a;q\n001;1,25\n001;2',delimiter=';')
        r=validate(p,{'article':0,'quantity':1},2,',')
        self.assertEqual(r['products'][0]['quantity'],'1.25');self.assertFalse(r['valid'])
    def test_bad_quotes(self):
        with self.assertRaises(ValueError):parse(b'a;b\n"oops',delimiter=';')
if __name__=='__main__':unittest.main()


class DropBadQuantityTest(unittest.TestCase):
    CSV = 'art;nom;miqdor\n001;Go‘sht;12,5\n002;Kartoshka;0\n003;Sut;\n004;Shakar;abc\n005;Un;-3\n006;Tuxum;30\n007;Guruch;0,000\n'.encode()

    def run_validate(self, drop, kind='inventory', extra=None):
        parsed = parse(self.CSV, delimiter=';')
        mapping = {'article': 0, 'name': 1, 'quantity': 2, **(extra or {})}
        return validate(parsed, mapping, 2, ',', kind, {'dropBadQuantity': drop, 'vatEnabled': False, 'priceMode': 'zero'})

    def test_off_by_default_keeps_errors(self):
        r = validate(parse(self.CSV, delimiter=';'), {'article': 0, 'name': 1, 'quantity': 2}, 2, ',')
        self.assertEqual(len(r['products']), 7)
        self.assertEqual(r['skipped'], [])
        self.assertFalse(r['valid'])

    def test_inventory_drops_empty_text_negative_but_keeps_zero(self):
        r = self.run_validate(True)
        self.assertEqual([p['article'] for p in r['products']], ['001', '002', '006', '007'])
        self.assertEqual({s['article']: s['reason'] for s in r['skipped']},
                         {'003': 'Miqdor bo‘sh', '004': 'Miqdor son emas', '005': 'Miqdor manfiy'})
        self.assertTrue(r['valid'])
        self.assertEqual([p['quantity'] for p in r['products']], ['12.5', '0', '30', '0.000'])

    def test_inventory_signed_zero_kept_as_zero(self):
        parsed = parse('art;nom;miqdor\n001;A;-0\n002;B;+0,0\n'.encode(), delimiter=';')
        r = validate(parsed, {'article': 0, 'name': 1, 'quantity': 2}, 2, ',', 'inventory', {'dropBadQuantity': True})
        self.assertTrue(r['valid']); self.assertEqual([p['quantity'] for p in r['products']], ['0', '0.0'])

    def test_invoice_still_drops_zero(self):
        r = self.run_validate(True, 'incoming')
        self.assertEqual({s['article']: s['reason'] for s in r['skipped']},
                         {'002': 'Miqdor 0', '003': 'Miqdor bo‘sh', '004': 'Miqdor son emas', '005': 'Miqdor manfiy', '007': 'Miqdor 0'})

    def test_works_for_invoices(self):
        r = self.run_validate(True, 'incoming')
        self.assertEqual(len(r['products']), 2)
        self.assertTrue(r['valid'])

    def test_option_type_checked(self):
        with self.assertRaises(ValueError):
            validate(parse(self.CSV, delimiter=';'), {'article': 0, 'quantity': 2}, 2, ',', 'inventory', {'dropBadQuantity': 'yes'})
