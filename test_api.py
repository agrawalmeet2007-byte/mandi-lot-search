import json
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from app import serve
from search import page,indian,present
from seed import connect,prepare

class CatalogueTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)/'test.db'
        prepare(self.path,200)
        self.db=connect(self.path)
        self.addCleanup(self.db.close)
        self.key=b'unit-test'

    def test_seed_idempotent_and_versioned(self):
        prepare(self.path,200)
        self.assertEqual(self.db.execute('SELECT count(*) FROM lots').fetchone()[0],200)
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0],2)

    def test_pages_with_ties_and_later_inserts(self):
        for sort,column,direction in [('newest','arrived','DESC'),('oldest','arrived','ASC'),
                                      ('price_asc','price_paise','ASC'),('price_desc','price_paise','DESC')]:
            with self.subTest(sort=sort):
                expected=[r[0] for r in self.db.execute(f'SELECT id FROM lots ORDER BY {column} {direction},id {direction}')]
                params={'sort':sort,'limit':'7'}
                seen=[]
                while True:
                    result=page(self.db,params,self.key)
                    seen.extend(r['id'] for r in result['items'])
                    if 'cursor' not in params:
                        prepare(self.path,len(expected)+10)
                    if result['next_cursor'] is None:
                        break
                    params['cursor']=result['next_cursor']
                self.assertEqual(seen,expected)

    def test_cursor_bound_to_filters_and_signature(self):
        cursor=page(self.db,{'limit':'1'},self.key)['next_cursor']
        for params in [{'cursor':cursor,'q':'rice'},{'cursor':cursor,'sort':'oldest'},{'cursor':'x'+cursor}]:
            with self.assertRaises(ValueError):
                page(self.db,params,self.key)

    def test_full_text_with_filters(self):
        items=page(self.db,{'q':'pusa basmati','state':'haryana','crop':'rice'},self.key)['items']
        self.assertTrue(items)
        self.assertTrue(all(i['variety']=='Pusa Basmati' and i['state']=='Haryana' for i in items))

    def test_empty_page(self):
        self.assertEqual(page(self.db,{'q':'noresults'},self.key),{'items':[],'next_cursor':None})

    def test_locale(self):
        self.assertEqual(indian(12345678),'1,23,45,678')
        display=present(dict(price_paise=12345678,kg=15000,arrived=0))['display']
        self.assertEqual(display,dict(price_per_quintal='₹1,23,456.78',quantity='15,000 kg',arrival='01/01/1970 05:30 IST'))

    def test_http_contract(self):
        server=serve(self.path,0,'example')
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            for path,auth,code in [('/health',False,200),('/v1/lots',False,401),
                                  ('/v1/lots?q=rice',True,200),('/v1/lots?limit=0',True,400),
                                  ('/v1/lots?sort=a&sort=b',True,400),('/v1/lots?bad=v',True,400),
                                  ('/openapi.json',False,200),('/missing',True,404)]:
                req=Request(f'http://127.0.0.1:{server.server_port}'+path,
                            headers={'Authorization':'Bearer example'} if auth else {})
                try:
                    response=urlopen(req)
                except HTTPError as exc:
                    response=exc
                with response:
                    self.assertEqual(response.status,code)
                    body=json.load(response)
                    if code>=400:
                        self.assertEqual(set(body['error']),{'code','message'})
        finally:
            server.shutdown()
            worker.join()
            server.server_close()
