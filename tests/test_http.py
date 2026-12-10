"""HTTP-Integrationstest mit temporärer DB; KI: ChatGPT. / HTTP集成测试。"""
import sys,tempfile,threading,unittest,json
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlencode,parse_qs,urlsplit
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import storage,sihan_web
from sihan_service import init,records,Workflow

class HTTPTest(unittest.TestCase):
    def test_complete_flow(self):
        with tempfile.TemporaryDirectory() as d:
            orig=storage.DB_FILE;storage.DB_FILE=Path(d)/'http.db';init();sihan_web.FLOW=Workflow()
            server=ThreadingHTTPServer(('127.0.0.1',0),sihan_web.Handler);threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
            def post(path,**form):
                with urlopen(Request(base+path,data=urlencode(form).encode()),timeout=5) as r: return r.geturl(),r.read().decode()
            def start(pid):
                url,body=post('/lookup',package_id=pid);self.assertIn(pid,body);return parse_qs(urlsplit(url).query)['attempt_id'][0]
            try:
                with urlopen(Request(base+'/qr',data=(ROOT/'data/qr/P002.png').read_bytes()),timeout=5) as r:self.assertEqual(json.load(r)['package_id'],'P002')
                aid=start('P002');_,body=post('/situation',attempt_id=aid,home='no');self.assertIn('Genehmigter Ablageort nutzbar?',body)
                _,body=post('/situation',attempt_id=aid,home='no',accessible='yes');self.assertIn('Paket am genehmigten Ablageort ablegen: Garage',body);self.assertEqual(len(records()),0)
                import os
                if os.getenv('HTML_PREVIEW'):Path(os.environ['HTML_PREVIEW']).write_text(body,encoding='utf-8')
                _,body=post('/confirm',attempt_id=aid,status='DELIVERED_TO_SAFE_PLACE');self.assertIn('Ergebnis lokal gespeichert.',body)
                post('/confirm',attempt_id=aid,status='DELIVERED_TO_SAFE_PLACE');self.assertEqual(len(records()),1)
                aid=start('P003');post('/situation',attempt_id=aid,home='no');post('/confirm',attempt_id=aid,status='NOT_DELIVERED',reason='Keine Genehmigung');self.assertEqual(len(records()),2)
                aid=start('P005');_,body=post('/situation',attempt_id=aid,home='no');self.assertIn('Abschluss gesperrt',body)
                with self.assertRaises(HTTPError) as err:post('/confirm',attempt_id=aid,status='NOT_DELIVERED',reason='Daten fehlen')
                self.assertEqual(err.exception.code,400);self.assertEqual(len(records()),2)
                with self.assertRaises(HTTPError):post('/lookup',package_id='P999')
                self.assertEqual(len(records()),2)
            finally:server.shutdown();server.server_close();storage.DB_FILE=orig
