"""Optionaler Browser-Test (Playwright); KI: ChatGPT. / 可选浏览器测试。"""
import sys,tempfile,threading,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import storage,sihan_web
from playwright.sync_api import sync_playwright
from sihan_service import init,records
from http.server import ThreadingHTTPServer

with tempfile.TemporaryDirectory() as d:
    storage.DB_FILE=Path(d)/'browser.db';init()
    server=ThreadingHTTPServer(('127.0.0.1',0),sihan_web.Handler)
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as pw:
            args={'headless':True,'args':['--no-sandbox']}
            if os.getenv('CHROMIUM_PATH'): args['executable_path']=os.getenv('CHROMIUM_PATH')
            browser=pw.chromium.launch(**args)
            page=browser.new_page(viewport={'width':1360,'height':1000})
            page.goto(base);page.locator('#qr').set_input_files(str(ROOT/'data/qr/P002.png'));page.locator('#scan').click();page.wait_for_url('**/?attempt_id=*');page.locator('#home').select_option('no');page.get_by_role('button',name='Empfehlung ermitteln').click();page.locator('#accessible').select_option('yes');page.get_by_role('button',name='Empfehlung ermitteln').click();assert 'Garage' in page.locator('.hud').inner_text();assert len(records())==0
            if os.getenv('SCREENSHOT_PATH'): page.screenshot(path=os.getenv('SCREENSHOT_PATH'),full_page=True)
            page.locator('#status').select_option('DELIVERED_TO_SAFE_PLACE');page.get_by_role('button',name='Ergebnis verbindlich bestätigen').click();page.get_by_text('Ergebnis lokal gespeichert.').wait_for();page.reload();assert len(records())==1
            page.goto(base);page.locator('#pid').fill('P003');page.get_by_role('button',name='Paket öffnen').click();page.locator('#home').select_option('no');page.get_by_role('button',name='Empfehlung ermitteln').click();page.locator('#status').select_option('NOT_DELIVERED');page.locator('#reason').fill('Keine Genehmigung');page.get_by_role('button',name='Ergebnis verbindlich bestätigen').click();page.get_by_text('Ergebnis lokal gespeichert.').wait_for();assert len(records())==2
            page.goto(base);page.locator('#pid').fill('P005');page.get_by_role('button',name='Paket öffnen').click();page.locator('#home').select_option('no');page.get_by_role('button',name='Empfehlung ermitteln').click();page.get_by_text('Abschluss gesperrt: Daten prüfen.').wait_for();assert page.locator('#status').count()==0;assert len(records())==2
            browser.close()
        print('PASS: QR-Upload, P002, P003, P005, Reload, SQLite (2 Datensätze).')
    finally: server.shutdown();server.server_close()
