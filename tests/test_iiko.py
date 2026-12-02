import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from src.iiko import Client, xml_root

class IikoTests(unittest.TestCase):
    def client(self):
        c=Client(); c.token='test-token';c.catalog=[{'id':'product-id','article':'001','name':'A & B','unit':'шт'}];c.stores=[{'id':'store-id','name':'Main','code':'1'}]
        return c
    def inventory(self,unit='шт'):
        return {'valid':True,'products':[{'article':'001','name':'A & B','unit':unit,'quantity':'1.25','errors':[]}]}
    def metadata(self):return {'storeId':'store-id','date':'2026-11-12T15:30','number':'INV-TEST','comment':'<test>&'}
    def test_preview(self):
        c=self.client();d=c.preview(self.inventory(),self.metadata());root=ET.fromstring(d['xml'])
        self.assertTrue(d['ready']);self.assertEqual(root.findtext('status'),'NEW');self.assertEqual(root.findtext('items/item/amountContainer'),'1.25');self.assertEqual(root.findtext('comment'),'<test>&')
    def test_server_numbering_and_distinct_documents(self):
        import json
        with tempfile.TemporaryDirectory() as temp, patch('src.iiko.data_dir',return_value=Path(temp)):
            c=self.client()
            metadata=self.metadata()
            metadata.pop('number')
            d=c.preview(self.inventory(),metadata)
            self.assertIsNone(ET.fromstring(d['xml']).find('documentNumber'))
            with patch.object(c,'request',return_value=b'<incomingInventoryValidationResult><valid>true</valid><documentNumber>000042</documentNumber></incomingInventoryValidationResult>') as req:
                self.assertEqual(c.submit(d['id'],True)['number'],'000042')
                records=[json.loads(x) for x in (Path(temp)/'reports/submissions.jsonl').read_text().splitlines()]
                self.assertEqual(records[-1]['number'],'000042')
                changed=self.inventory()
                changed['products'][0]['quantity']='2'
                d=c.preview(changed,metadata)
                self.assertTrue(c.submit(d['id'],True)['success'])
                self.assertEqual(req.call_count,2)
    def test_unit_mismatch_blocks(self):self.assertFalse(self.client().preview(self.inventory('кг'),self.metadata())['ready'])
    def test_unknown_store(self):
        with self.assertRaises(ValueError):self.client().preview(self.inventory(),{**self.metadata(),'storeId':'other'})
    def test_invalid_date(self):
        with self.assertRaises(ValueError):self.client().preview(self.inventory(),{**self.metadata(),'date':'2026-02-30T10:00'})
    def test_confirmation(self):
        c=self.client();d=c.preview(self.inventory(),self.metadata())
        with self.assertRaises(ValueError):c.submit(d['id'],False)
    def test_submit_and_duplicate(self):
        with tempfile.TemporaryDirectory() as temp:
            # Override the module path so the durable journal stays in the test directory.
            fake=Path(temp)/'src'/'iiko.py'
            with patch('src.iiko.__file__',str(fake)):
                c=self.client();d=c.preview(self.inventory(),self.metadata())
                with patch.object(c,'request',return_value=b'<incomingInventoryValidationResult><valid>true</valid><warning>false</warning></incomingInventoryValidationResult>') as req:
                    self.assertTrue(c.submit(d['id'],True)['success']);self.assertEqual(req.call_count,1)
                    d=c.preview(self.inventory(),self.metadata())
                    with self.assertRaises(ValueError):c.submit(d['id'],True)
                    self.assertEqual(req.call_count,1)
    def test_http_success_is_not_acceptance(self):
        with tempfile.TemporaryDirectory() as temp, patch('src.iiko.__file__',str(Path(temp)/'src'/'iiko.py')):
            c=self.client();d=c.preview(self.inventory(),self.metadata())
            with patch.object(c,'request',return_value=b'<incomingInventoryValidationResult><valid>false</valid></incomingInventoryValidationResult>'):
                self.assertFalse(c.submit(d['id'],True)['success'])
    def test_timeout_prevents_retry(self):
        with tempfile.TemporaryDirectory() as temp, patch('src.iiko.__file__',str(Path(temp)/'src'/'iiko.py')):
            c=self.client();d=c.preview(self.inventory(),self.metadata())
            with patch.object(c,'request',side_effect=ValueError('timeout')) as req:
                with self.assertRaises(ValueError):c.submit(d['id'],True)
                d=c.preview(self.inventory(),self.metadata())
                with self.assertRaises(ValueError):c.submit(d['id'],True)
                self.assertEqual(req.call_count,1)
    def test_no_dtd(self):
        with self.assertRaises(ValueError):xml_root(b'<!DOCTYPE x><x/>')
