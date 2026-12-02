import io
import ssl
import unittest
import urllib.error
import urllib.parse
from unittest.mock import patch, MagicMock
from src.iiko import Client

class TransportTests(unittest.TestCase):
    def test_login_form_encoding(self):
        response=MagicMock()
        response.__enter__.return_value.read.return_value=b'12345678-1234-1234-1234-123456789abc'
        opener=MagicMock();opener.open.return_value=response
        with patch('src.iiko.urllib.request.build_opener',return_value=opener):
            c=Client();c.login(' user+one ', 'p&ss')
        req=opener.open.call_args.args[0]
        self.assertEqual(req.method,'POST')
        self.assertEqual(req.full_url,'https://kompaniya.iiko.it/resto/api/auth')
        self.assertEqual(req.get_header('Content-type'),'application/x-www-form-urlencoded')
        form=urllib.parse.parse_qs(req.data.decode())
        self.assertEqual(form['login'],['user+one'])
        self.assertEqual(len(form['pass'][0]),40)
        self.assertNotIn(b'p&ss',req.data)
    def test_error_redacts_credentials(self):
        error=urllib.error.HTTPError('https://example',500,'error',{},io.BytesIO(b'Failure login=user pass=abc123 key=secret-token'))
        opener=MagicMock();opener.open.side_effect=error
        c=Client();c.token='secret-token'
        with patch('src.iiko.urllib.request.build_opener',return_value=opener):
            with self.assertRaises(ValueError) as ctx:c.request('/auth','POST',form={'login':'user','pass':'abc123'})
        text=str(ctx.exception)
        for value in ('abc123','secret-token','login=user'):self.assertNotIn(value,text)
        self.assertIn('Server javobi',text)
    def test_xml_content_type(self):
        opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=b'<x/>'
        with patch('src.iiko.urllib.request.build_opener',return_value=opener):Client().request('/documents/import/incomingInventory','POST',body=b'<document/>')
        req=opener.open.call_args.args[0]
        self.assertEqual(req.get_header('Content-type'),'application/xml; charset=utf-8')
    def test_accept_matches_parser(self):
        for path, accept in [('/corporation/stores','application/xml'),('/documents/import/incomingInventory','application/xml'),('/v2/entities/products/list','application/json'),('/v2/entities/list','application/json'),('/auth','text/plain')]:
            with self.subTest(path=path):
                opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=b''
                with patch('src.iiko.urllib.request.build_opener',return_value=opener):Client().request(path)
                self.assertEqual(opener.open.call_args.args[0].get_header('Accept'),accept)
    def test_non_xml_diagnostic(self):
        from src.iiko import xml_root
        with self.assertRaisesRegex(ValueError,'JSON'):
            xml_root(b'[{"id":"private-value"}]')
