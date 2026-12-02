import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET
from src.importer import parse, validate
from src.iiko import Client

class InvoiceTests(unittest.TestCase):
    def data(self, row='001;A;шт;2;100;224;12'):
        return validate(parse(row.encode(),delimiter=';'),dict(article=0,name=1,unit=2,quantity=3,price=4,total=5,vat=6),document_type='incoming')
    def setup_client(self):
        c=Client();c.token='test';c.catalog=[dict(id='product',article='001',name='A',unit='шт',unitId='unit')];c.stores=[dict(id='store',name='Main')]
        c.parties={k:[dict(id='party',name='Partner')] for k in ('incoming','outgoing')}
        return c
    def meta(self,kind):
        return dict(type=kind,storeId='store',partyId='party',date='2026-11-13T12:34',number='TEST-1',externalNumber='Supplier-1')
    def test_financial_errors(self):
        for row in ['001;A;шт;0;100;0;12','001;A;шт;2;100;200;12','001;A;шт;2;100;224;', '001;A;шт;2;-100;224;12','001;A;шт;2;100;402;101']:
            with self.subTest(row=row): self.assertFalse(self.data(row)['valid'])
        self.assertTrue(self.data()['valid'])
        self.assertTrue(self.data('001;A;шт;3;0.333;1;0')['valid'])
    def test_required_mapping(self):
        with self.assertRaises(ValueError):validate(parse(b'001;2',delimiter=';'),{'article':0,'quantity':1},document_type='outgoing')
    def test_incoming_xml(self):
        d=self.setup_client().preview(self.data(),self.meta('incoming'));root=ET.fromstring(d['xml'])
        self.assertIsNone(root.find('documentNumber'));self.assertEqual(root.findtext('incomingDocumentNumber'),'Supplier-1')
        self.assertEqual(root[0].tag,'items');self.assertEqual(root.findtext('dateIncoming'),'13.11.2026')
        self.assertEqual(root.findtext('useDefaultDocumentTime'),'true');self.assertEqual(root.findtext('supplier'),'party')
        self.assertEqual(root.findtext('items/item/amountUnit'),'unit');self.assertEqual(root.findtext('items/item/vatSum'),'24.00')
        self.assertEqual(root.findtext('items/item/store'),root.findtext('defaultStore'));self.assertEqual(d['total'],'224.00')
    def test_outgoing_xml(self):
        root=ET.fromstring(self.setup_client().preview(self.data(),self.meta('outgoing'))['xml'])
        self.assertIsNone(root.find('documentNumber'))
        self.assertEqual(root.findtext('dateIncoming'),'2026-11-13T12:34:00');self.assertEqual(root.findtext('defaultStoreId'),'store')
        self.assertIsNone(root.find('items/item/storeId'));self.assertEqual(root.findtext('counteragentId'),'party');self.assertEqual(root.findtext('status'),'NEW')
    def test_failed_preview_clears_draft(self):
        c=self.setup_client();c.preview(self.data(),self.meta('incoming'))
        with self.assertRaises(ValueError):c.preview(self.data(),{**self.meta('incoming'),'partyId':'unknown'})
        self.assertEqual(c.drafts,{})
    def test_routes_and_dedup_per_kind(self):
        with tempfile.TemporaryDirectory() as tmp, patch('src.iiko.__file__',str(Path(tmp)/'src/iiko.py')):
            c=self.setup_client()
            with patch.object(c,'request',return_value=b'<documentValidationResult><valid>true</valid></documentValidationResult>') as request:
                for kind,endpoint in [('incoming','incomingInvoice'),('outgoing','outgoingInvoice')]:
                    d=c.preview(self.data(),self.meta(kind));self.assertTrue(c.submit(d['id'],True)['success'])
                    self.assertEqual(request.call_args.args[0],'/documents/import/'+endpoint)
                    d=c.preview(self.data(),self.meta(kind))
                    with self.assertRaises(ValueError):c.submit(d['id'],True)
                self.assertEqual(request.call_count,2)
    def test_counterparty_projection(self):
        c=self.setup_client()
        with patch.object(c,'request',return_value=b'<employees><employee><id>1</id><name>A</name><phone>secret</phone></employee><employee><id>2</id><deleted>true</deleted></employee></employees>') as req:
            self.assertEqual(c.counterparties('outgoing'),{'parties':[{'id':'1','name':'A','code':''}]})
            self.assertEqual(req.call_args.kwargs['query']['client'],'true')
    def test_optional_financial_columns(self):
        parsed=parse('001;A;шт;2;100'.encode(),delimiter=';')
        mapping=dict(article=0,name=1,unit=2,quantity=3,price=4)
        for kind in ('incoming','outgoing'):
            result=validate(parsed,mapping,document_type=kind,options={'vatEnabled':False})
            self.assertTrue(result['valid']);self.assertEqual(result['products'][0]['vat'],'0');self.assertEqual(result['products'][0]['total'],'200.00')
            root=ET.fromstring(self.setup_client().preview(result,self.meta(kind))['xml'])
            self.assertEqual(root.findtext('items/item/vatPercent'),'0')
            self.assertEqual(root.findtext('items/item/vatSum'),'0.00')
    def test_explicit_zero_prices(self):
        parsed=parse('001;A;шт;2'.encode(),delimiter=';')
        mapping=dict(article=0,name=1,unit=2,quantity=3)
        result=validate(parsed,mapping,document_type='incoming',options={'vatEnabled':False,'priceMode':'zero'})
        self.assertTrue(result['valid']);self.assertEqual(result['products'][0]['total'],'0.00')
        self.assertTrue(result['products'][0]['warnings'])
        with self.assertRaises(ValueError):validate(parsed,mapping,document_type='incoming')
    def test_disabled_vat_ignores_old_mapping(self):
        parsed=parse('001;A;шт;2;100;bad'.encode(),delimiter=';')
        result=validate(parsed,dict(article=0,name=1,unit=2,quantity=3,price=4,vat=5),document_type='incoming',options={'vatEnabled':False})
        self.assertTrue(result['valid'])

class CounterpartyFallbackTests(unittest.TestCase):
    def test_outgoing_falls_back_to_suppliers(self):
        from src.iiko import Client
        c = Client(); c.token = 'x'
        def fake(path, *a, **k):
            if path == '/employees/search': return b'<employees></employees>'
            if path == '/suppliers': return b'<employees><employee><id>7</id><name>RMS 1</name></employee></employees>'
            raise AssertionError(path)
        with patch.object(c, 'request', side_effect=fake):
            self.assertEqual(c.counterparties('outgoing'), {'parties':[{'id':'7','name':'RMS 1','code':''}]})

    def test_logout_clears_token_when_expired(self):
        from src.iiko import Client
        c = Client(); c.token = 'x'
        with patch.object(c, 'request', side_effect=ValueError('iiko HTTP 401. expired')):
            c.logout()
        self.assertIsNone(c.token)

class StoreNameTests(unittest.TestCase):
    def test_store_names_include_department_and_stay_unique(self):
        from src.iiko import Client
        stores = (b'<corporateItemDtoes>'
                  b'<corporateItemDto><id>s1</id><parentId>d1</parentId><name>Central 1</name><code></code></corporateItemDto>'
                  b'<corporateItemDto><id>s2</id><parentId>d2</parentId><name>Central 1</name><code></code></corporateItemDto>'
                  b'<corporateItemDto><id>s3</id><name>Dup</name></corporateItemDto>'
                  b'<corporateItemDto><id>s4abcdefgh</id><name>Dup</name></corporateItemDto>'
                  b'</corporateItemDtoes>')
        deps = (b'<corporateItemDtoes><corporateItemDto><id>d1</id><name>RMS 1</name></corporateItemDto>'
                b'<corporateItemDto><id>d2</id><name>RMS 2</name></corporateItemDto></corporateItemDtoes>')
        def fake(path, *a, **k):
            if path == '/v2/entities/products/list': return b'[]'
            if path == '/v2/entities/list': return b'[]'
            if path == '/corporation/stores': return stores
            if path == '/corporation/departments': return deps
            raise AssertionError(path)
        c = Client(); c.token = 'x'
        with patch.object(c, 'request', side_effect=fake):
            names = [s['name'] for s in c.sync()['stores']]
        self.assertEqual(names[:2], ['RMS 1: Central 1', 'RMS 2: Central 1'])
        self.assertEqual(len(set(names)), 4)

class ServerAddressTests(unittest.TestCase):
    def test_set_server(self):
        c = Client()
        self.assertEqual(c.set_server('Kompaniya.iiko.it'), 'https://kompaniya.iiko.it')
        self.assertEqual(c.set_server('https://x.example.com:8443/resto/api/'), 'https://x.example.com:8443')
        for bad in ('', 'http://a.iiko.it', 'https://u:p@a.iiko.it', 'https://a.iiko.it/other', 'https://a.iiko.it:99999', 'https://a.iiko.it?x=1'):
            with self.assertRaises(ValueError): c.set_server(bad)
        c.token = 'x'
        with self.assertRaises(ValueError): c.set_server('b.iiko.it')

