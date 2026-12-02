import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.settings import ProductSettings
from src.matching import match
import test_iiko

class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'settings.json';self.settings=ProductSettings(self.path)
        self.catalog=[dict(id='p1',article='001',name='Sous',unit='кг')]
    def test_persistence_update_delete_and_server_scope(self):
        self.settings.save('server-a',self.catalog,'p1','1,25','10')
        self.assertEqual(ProductSettings(self.path).list('server-a')[0]['minimum'],'1.25')
        self.assertEqual(self.settings.list('server-b'),[])
        self.settings.save('server-a',self.catalog,'p1','2','20');self.assertEqual(len(self.settings.list('server-a')),1)
        self.settings.delete('server-b','p1');self.assertEqual(len(self.settings.list('server-a')),1)
        self.settings.delete('server-a','p1');self.assertEqual(self.settings.list('server-a'),[])
    def test_invalid_limits_do_not_overwrite(self):
        self.settings.save('a',self.catalog,'p1','0','5')
        for minimum,maximum in [('6','5'),('-1','5'),('NaN','5'),('','5'),('0','Infinity')]:
            with self.assertRaises(ValueError):self.settings.save('a',self.catalog,'p1',minimum,maximum)
        self.assertEqual(self.settings.list('a')[0]['maximum'],'5')
        with self.assertRaises(ValueError):self.settings.save('a',self.catalog,'missing','0','1')
    def test_boundary_warning_does_not_block(self):
        self.settings.save('a',self.catalog,'p1','2','5')
        for quantity,warnings in [('1',1),('2',0),('5',0),('6',1)]:
            data={'products':[dict(article='001',name='Sous',unit='кг',quantity=quantity,errors=[])]}
            result=self.settings.annotate('a',match(data,self.catalog))
            self.assertEqual(result['matched'],1);self.assertEqual(result['limitWarningRows'],warnings)
    def test_name_is_exact_and_required(self):
        for name in ['sous','Sou s','','Sous ']:
            self.assertEqual(match({'products':[dict(article='001',name=name,unit='кг',errors=[])]},self.catalog)['rows'][0]['status'],'name_mismatch')
    def test_user_approved_name_fix(self):
        data=lambda name:{'products':[dict(article='001',name=name,unit='кг',line=7,errors=[])]}
        row=match(data('Sous 1,5'),self.catalog)['rows'][0];self.assertEqual(row['status'],'name_mismatch')
        row=match(data('Sous 1,5'),self.catalog,{'7':'Sous'})['rows'][0]
        self.assertEqual(row['status'],'matched');self.assertTrue(row['nameFixed']);self.assertEqual(row['source']['name'],'Sous 1,5')
        # A fix for another line, or to a name that is not the iiko name, changes nothing.
        self.assertEqual(match(data('Sous 1,5'),self.catalog,{'8':'Sous'})['rows'][0]['status'],'name_mismatch')
        self.assertEqual(match(data('Sous 1,5'),self.catalog,{'7':'Sous 1,5'})['rows'][0]['status'],'name_mismatch')
        self.assertEqual(match(data(''),self.catalog,{'7':'Sous'})['rows'][0]['status'],'name_mismatch')
        for bad in [['Sous'],{'x':'Sous'},{'7':5}]:
            with self.assertRaises(ValueError):match(data('Sous'),self.catalog,bad)
    def test_corrupt_file_not_overwritten(self):
        self.path.write_text('bad')
        with self.assertRaises(ValueError):self.settings.save('a',self.catalog,'p1','0','5')
        self.assertEqual(self.path.read_text(),'bad')
    def test_preview_warns_but_name_mismatch_blocks(self):
        c=test_iiko.IikoTests().client();meta=test_iiko.IikoTests().metadata();inventory=test_iiko.IikoTests().inventory()
        root=Path(self.temp.name);settings=ProductSettings(root/'reports/product-settings.json')
        settings.save(c.root,c.catalog,'product-id','2','5')
        with patch('src.iiko.data_dir',return_value=root):
            draft=c.preview(inventory,meta);self.assertTrue(draft['ready']);self.assertEqual(draft['matching']['limitWarningRows'],1)
            inventory['products'][0]['name']='Other'
            self.assertFalse(c.preview(inventory,meta)['ready']);self.assertEqual(c.drafts,{})

class SettingsApiTests(unittest.TestCase):
    def test_server_save_and_delete_routes(self):
        import server
        client=test_iiko.IikoTests().client()
        handler=object.__new__(server.Handler)
        with tempfile.TemporaryDirectory() as temp, patch.object(server,'CLIENT',client), patch.object(server,'data_dir',return_value=Path(temp)):
            handler.path='/iiko/settings/save'
            result=handler.iiko_action({'productId':'product-id','minimum':'2','maximum':'4','name':'forged','unit':'forged'})
            self.assertEqual(result['products'][0]['name'],'A & B');self.assertEqual(result['products'][0]['unit'],'шт')
            handler.path='/iiko/settings';self.assertEqual(handler.iiko_action({})['products'],result['products'])
            handler.path='/iiko/settings/delete';self.assertEqual(handler.iiko_action({'productId':'product-id'})['products'],[])
            client.token=None
            with self.assertRaises(ValueError):handler.iiko_action({'productId':'product-id'})

class LandingCheckTests(unittest.TestCase):
    def test_preflight_without_metadata_and_name_block(self):
        import server, base64
        client=test_iiko.IikoTests().client()
        handler=object.__new__(server.Handler);handler.path='/iiko/check'
        with tempfile.TemporaryDirectory() as temp, patch.object(server,'CLIENT',client), patch.object(server,'data_dir',return_value=Path(temp)):
            settings=ProductSettings(Path(temp)/'reports/product-settings.json')
            settings.save(client.root,client.catalog,'product-id','2','5')
            def check(name):
                return handler.iiko_action({'data':base64.b64encode(('001;'+name+';шт;1').encode()).decode(),'delimiter':';','mapping':{'article':0,'name':1,'unit':2,'quantity':3},'start':1})
            good=check('A & B');self.assertTrue(good['ready']);self.assertEqual(good['matching']['limitWarningRows'],1)
            bad=check('Wrong name');self.assertFalse(bad['ready']);self.assertEqual(bad['matching']['rows'][0]['status'],'name_mismatch')
            self.assertEqual(client.drafts,{})
