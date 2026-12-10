"""Deutschsprachige Brillensimulation; KI-Unterstützung: ChatGPT. / 德语眼镜模拟界面。"""
import argparse
import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit, urlencode
from sihan_service import Workflow, init, records, metrics, decode_qr, SUCCESS, LOCK

FLOW = Workflow()
E = lambda s: html.escape(str(s), quote=True)
LABELS = {'DELIVERED':'Persönlich zugestellt','DELIVERED_TO_SAFE_PLACE':'Genehmigt abgelegt','NOT_DELIVERED':'Nicht zugestellt','pending':'Wartet auf Synchronisierung','broker_received':'Broker empfangen (ohne ThingsBoard)','thingsboard_synced':'ThingsBoard MQTT bestätigt','retry':'Synchronisierung wird wiederholt'}
STYLE = '''*{box-sizing:border-box}body{margin:0;background:#f2f3f5;color:#18212b;font:16px/1.5 system-ui,sans-serif}header{background:#ffcc00;padding:18px 5%;display:flex;align-items:center;justify-content:space-between;gap:12px;border-bottom:5px solid #d40511}header strong{font-size:22px}header span{font-size:13px;font-weight:600}main{max-width:1060px;margin:24px auto;padding:0 18px}.intro{display:flex;gap:16px;align-items:baseline;justify-content:space-between}h1{font-size:30px;margin:0}h2{font-size:20px;margin:0 0 14px}h3{margin:0 0 8px}p{margin:8px 0 16px}.layout{display:grid;grid-template-columns:1fr 1.15fr;gap:18px}.card{background:white;border:1px solid #dfe3e7;border-radius:12px;padding:22px;margin:16px 0;box-shadow:0 3px 12px #17202a09}.hud{background:#142333;color:#eef6fa;border:2px solid #607b8b;border-radius:18px;padding:23px;margin:16px 0;min-height:320px}.hud .eyebrow{color:#a7d8dd}.eyebrow{font-size:12px;letter-spacing:1.6px;font-weight:700;text-transform:uppercase}.hud .address{font-size:27px;font-weight:700}.hud hr{border:0;border-top:1px solid #526574;margin:18px 0}.notice{border-left:4px solid #ffcc00;background:#fff7d1;color:#302600;padding:12px;border-radius:5px;margin:15px 0}.hud .notice{background:#28414b;color:#f4ffff;border-color:#76dfc4}.error{background:#fff0ee;border-left:4px solid #d40511;padding:12px;margin:12px 0}.done{background:#e8f7ed;border-left:4px solid #23834b;padding:12px;margin:14px 0}label{display:block;font-weight:600;margin:12px 0 6px}input:not([type=hidden]),select{font:inherit;width:100%;padding:11px;border:1px solid #b5c0c8;border-radius:7px;background:white}button,.btn{display:inline-block;background:#ffcc00;color:#1c1c1c;border:0;border-radius:7px;padding:12px 16px;font:inherit;font-weight:700;text-decoration:none;cursor:pointer;margin:12px 0 0}button.secondary,.btn.secondary{background:#e8ecf1}.muted{color:#64717e;font-size:13px}.hud .muted{color:#b4c6cf}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.stat{background:white;padding:13px;border:1px solid #e0e4e9;border-radius:9px}.stat strong{font-size:26px;display:block}.tablewrap{overflow:auto}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:10px;border-bottom:1px solid #e1e4e8;vertical-align:top}footer{font-size:12px;color:#64717e;margin:24px 0}a{color:inherit}@media(max-width:720px){.layout{grid-template-columns:1fr}.stats{grid-template-columns:1fr 1fr}.intro{display:block}header span{display:none}}'''


def page(a=None,error=''):
    rows = records(); k=metrics(rows)
    p = a['package'] if a else None
    action = (a['result'] or {}).get('action') if a else None
    aid = a['attempt_id'] if a else ''
    hidden=f'<input type="hidden" name="attempt_id" value="{E(aid)}">'
    control=''
    if a and a['saved']:
        control=f'<div class="done"><strong>Ergebnis lokal gespeichert.</strong><br>{E(LABELS[a["saved"]["actual_status"]])}<br><small>Versuch-ID: {E(aid)}</small></div><a class="btn secondary" href="/">Neuen Versuch starten</a>'
    elif a:
        home = a['recipient_home']; acc = a['accessible']
        def options(v):
            return ''.join(f'<option value="{val}" {"selected" if v is b else ""}>{label}</option>' for val,b,label in [('',None,'Bitte auswählen'),('yes',True,'Ja'),('no',False,'Nein')])
        control=f'<form method="post" action="/situation">{hidden}<label for="home">Empfänger zu Hause?</label><select id="home" name="home" required>{options(home)}</select>'
        if action=='CHECK_LOCATION' or (home is False and p['dropoff_authorized']=='true' and p['dropoff_location']):
            control+=f'<label for="accessible">Genehmigter Ablageort nutzbar?</label><select id="accessible" name="accessible">{options(acc)}</select>'
        control+='<button type="submit">Empfehlung ermitteln</button></form>'
        if action in (*SUCCESS,'REDELIVERY'):
            opts=f'<option value="{SUCCESS[action]}">{E(LABELS[SUCCESS[action]])}</option>' if action in SUCCESS else ''
            control+=f'<hr><form method="post" action="/confirm">{hidden}<label for="status">Tatsächliches Ergebnis</label><select id="status" name="status" required><option value="">Bitte auswählen</option>{opts}<option value="NOT_DELIVERED">Nicht zugestellt</option></select><label for="reason">Grund (bei Nichtzustellung erforderlich)</label><input id="reason" name="reason" maxlength="300" placeholder="z. B. Empfänger abwesend"><button type="submit">Ergebnis verbindlich bestätigen</button></form>'
        if action in ('CHECK_DATA','CHECK_PACKAGE'):
            control+='<div class="error">Abschluss gesperrt: Daten prüfen.</div>'
        control+='<p><a href="/">Versuch abbrechen / neues Paket</a></p>'
    else:
        control='<p class="muted">Paket zuerst identifizieren. Die Empfehlung wird erst nach Auswahl der Situation erzeugt.</p>'
    if p:
        hud=f'<div class="eyebrow">Paket erkannt · {E(p["package_id"])}</div><p class="address">{E(p["address"])}</p><p>{E(p["recipient_name"])} · {E(p["floor"])}</p><hr><div class="eyebrow">Zustellhinweis</div><p>{E(p["delivery_note"])}</p><div class="eyebrow">Ablagegenehmigung</div><p>{"Ja · "+E(p["dropoff_location"] or "Ort fehlt") if p["dropoff_authorized"]=="true" else "Nein"}</p>'
        hud+=f'<div class="notice"><strong>Empfehlung</strong><br>{E(a["result"]["message"]) if a["result"] else "Situation auswählen."}</div>'
        if a['saved']: hud+=f'<div class="eyebrow">Bestätigtes Ergebnis</div><p>{E(LABELS[a["saved"]["actual_status"]])}</p>'
    else: hud='<div class="eyebrow">Sichtfeld · Bereitschaft</div><p class="address">Paket identifizieren</p><p>Adresse, Hinweis und Handlungsempfehlung erscheinen hier.</p><hr><p class="muted">Nur im Stillstand nutzen. Diese Ansicht simuliert eine Datenbrille auf dem Bildschirm.</p>'
    table=''.join(f'<tr><td>{E(r["package_id"])}</td><td>{E(LABELS.get(r["actual_status"],r["actual_status"]))}</td><td>{E(r["failure_reason"] or "—")}</td><td>{E(LABELS.get(r["sync_status"],r["sync_status"]))}</td></tr>' for r in rows[:30]) or '<tr><td colspan="4">Noch keine bestätigten Versuche.</td></tr>'
    stats=''.join(f'<div class="stat"><small>{label}</small><strong>{value}</strong></div>' for label,value in [('Versuche',k['attempt_count']),('Erfolgreich',k['successful_count']),('Nicht zugestellt',k['failed_count']),('Ø Dauer',str(k['mean_duration_s'])+' s')])
    return f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Smart Delivery Assistant</title><style>{STYLE}</style></head><body><header><strong>SMART DELIVERY ASSISTANT</strong><span>HSBI · SMSD · DEMO</span></header><main><div class="intro"><h1>Zustellassistent</h1><span class="muted">Fiktive Daten · keine DHL-Anbindung</span></div>{'<div class="error" role="alert">'+E(error)+'</div>' if error else ''}<div class="layout"><div><section class="card"><h2>01 · Paket identifizieren</h2><form method="post" action="/lookup" id="lookup"><label for="pid">Paketnummer</label><input name="package_id" id="pid" required placeholder="P001–P005" maxlength="30" value="{E(p['package_id']) if p else ''}"><button type="submit">Paket öffnen</button></form><label for="qr">QR-Code als Bild / Foto</label><input type="file" id="qr" accept="image/*"><button type="button" class="secondary" id="scan">QR-Code lesen</button><p class="muted" id="qrmsg" role="status">Demo-QR-Codes: siehe Ordner data/qr.</p></section><section class="card"><h2>02 · Situation & Bestätigung</h2>{control}</section></div><div><section class="hud"><div class="eyebrow">Smart Glasses · Simulation</div><hr>{hud}</section><p class="muted">Keine automatische Zustellung. Die Entscheidung und physische Handlung bleiben beim Menschen.</p></div></div><section><h2>03 · Lokale Übersicht</h2><div class="stats">{stats}</div><div class="card tablewrap"><a href="{('/?attempt_id='+E(aid)) if a else '/'}">Übersicht aktualisieren</a><table><thead><tr><th>Paket</th><th>Ergebnis</th><th>Grund</th><th>IoT-Status</th></tr></thead><tbody>{table}</tbody></table><p class="muted">Max. 30 letzte Versuche. Dauer misst nur die Demo-Bedienung. Kein Nachweis realer Effizienz.</p></div></section><footer>Studienprototyp · Zhenning Yu / Sihan Liu · KI-Unterstützung: ChatGPT (UI und Integration)</footer></main><script>document.getElementById('scan').onclick=async()=>{{const f=document.getElementById('qr').files[0], msg=document.getElementById('qrmsg');if(!f){{msg.textContent='Bitte zuerst ein Bild auswählen.';return;}}if(f.size>8000000){{msg.textContent='Bild zu groß (max. 8 MB).';return;}}try{{const r=await fetch('/qr',{{method:'POST',body:f}}), j=await r.json();if(!r.ok)throw Error(j.error);document.getElementById('pid').value=j.package_id;document.getElementById('lookup').requestSubmit();}}catch(e){{msg.textContent=e.message;}}}};</script></body></html>'''


class Handler(BaseHTTPRequestHandler):
    def respond(self, body, status=200, mime='text/html; charset=utf-8'):
        b=body.encode('utf-8'); self.send_response(status);self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(b)
    def redirect(self, aid):
        self.send_response(303);self.send_header('Location','/?'+urlencode({'attempt_id':aid}));self.end_headers()
    def do_GET(self):
        url=urlsplit(self.path)
        if url.path!='/': self.respond('Nicht gefunden',404);return
        aid=parse_qs(url.query).get('attempt_id',[''])[0]
        with LOCK: self.respond(page(FLOW.attempts.get(aid)))
    def do_POST(self):
        path=urlsplit(self.path).path; a=None
        # Nur lokale Demo; keine fremden Browser-Ursprünge akzeptieren. / 仅本地演示，拒绝跨站请求。
        origin=self.headers.get('Origin')
        if origin and origin!='http://'+self.headers.get('Host',''):
            self.respond('Anfrage abgelehnt',403);return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8_000_000: raise ValueError('Ungültige Anfragegröße.')
            raw=self.rfile.read(n)
            if path=='/qr':
                self.respond(json.dumps({'package_id':decode_qr(raw)}),mime='application/json');return
            if n>10000: raise ValueError('Formular zu groß.')
            form={k:v[0] for k,v in parse_qs(raw.decode(),keep_blank_values=True).items()}
            with LOCK:
                if path=='/lookup': a=FLOW.start(form.get('package_id',''))
                elif path in ('/situation','/confirm'):
                    a=FLOW.attempts.get(form.get('attempt_id'))
                    if not a: raise ValueError('Versuch nicht gefunden. Bitte neu starten.')
                    if path=='/situation': FLOW.situation(a,{'yes':True,'no':False}.get(form.get('home')),{'yes':True,'no':False}.get(form.get('accessible')))
                    else: FLOW.confirm(a,form.get('status',''),form.get('reason',''))
                else: self.respond('Nicht gefunden',404);return
                self.redirect(a['attempt_id'])
        except (ValueError, KeyError) as e:
            if path=='/qr': self.respond(json.dumps({'error':str(e)}),400,'application/json')
            else: self.respond(page(a,str(e)),400)
        except Exception as e:
            print('Fehler:',type(e).__name__,str(e))
            if path=='/qr': self.respond(json.dumps({'error':'QR-Verarbeitung fehlgeschlagen. Abhängigkeiten prüfen.'}),500,'application/json')
            else: self.respond(page(a,'Speicherung oder Verarbeitung fehlgeschlagen. Bitte erneut versuchen.'),500)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8501);args=parser.parse_args()
    init(); server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'Smart Delivery Assistant: http://127.0.0.1:{args.port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
