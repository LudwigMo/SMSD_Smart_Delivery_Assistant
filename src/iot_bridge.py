"""MQTT-Publisher und Subscriber für den lokalen Prototyp; KI: ChatGPT. / MQTT发布订阅与ThingsBoard桥接。"""
import json
import os
import queue
import time
from threading import Event
from uuid import uuid4
from datetime import datetime
from sihan_service import FIELDS, init, records, mark_sync, metrics
import storage

TOPIC = 'smsd/delivery/attempts/v1'
TB_TOPIC = 'v1/devices/me/telemetry'


def event_for(row):
    # Die Versuch-ID ist zugleich Event-ID; Wiederholungen bleiben identisch. / 尝试ID同时作为事件ID。
    return {'schema_version':1,'event_id':row['attempt_id'], 'event_type':'delivery_attempt_confirmed', 'attempt':{key:row[key] for key in FIELDS}}


def verify_event(event, rows):
    if not isinstance(event,dict) or event.get('schema_version')!=1 or event.get('event_type')!='delivery_attempt_confirmed':
        raise ValueError('Unbekanntes Ereignisformat.')
    a=event.get('attempt')
    if not isinstance(a,dict) or set(a)!=set(FIELDS) or a['attempt_id']!=event.get('event_id'):
        raise ValueError('Ungültige Event-ID oder Felder.')
    storage.validate_attempt(**a)
    row=next((r for r in rows if r['attempt_id']==a['attempt_id']),None)
    if row is None or event_for(row)!=event:
        raise ValueError('Ereignis entspricht keinem lokal bestätigten Versuch.')
    return row


def telemetry(row, rows):
    # Keine Namen, Adressen oder Freitextgründe an ThingsBoard. / 看板不发送姓名地址及自由文本。
    duration=(datetime.fromisoformat(row['confirmed_at'])-datetime.fromisoformat(row['started_at'])).total_seconds()
    return {**metrics(rows), 'last_event_id':row['attempt_id'], 'last_result':row['actual_status'], 'last_duration_s':round(duration,2)}


def handle_event(event, tb_publish=None):
    """Prüft Empfang und leitet einen absoluten KPI-Stand weiter. / 校验接收并发送绝对指标，避免重复累加。"""
    rows=records(); row=verify_event(event, rows); aid=row['attempt_id']
    if row['sync_status']=='thingsboard_synced' or (row['sync_status']=='broker_received' and tb_publish is None):
        return row['sync_status']
    if tb_publish is not None:
        tb_publish(telemetry(row,rows))
        # Dies ist MQTT-PUBACK, kein Beweis der Anzeige im Dashboard. / PUBACK不等于已验证看板显示。
        status='thingsboard_synced'
    else: status='broker_received'
    mark_sync(aid,status)
    return status


def publish(client, topic, payload):
    info=client.publish(topic,json.dumps(payload,ensure_ascii=False),qos=1,retain=False)
    if info.rc!=0: raise RuntimeError(f'MQTT publish rc={info.rc}')
    info.wait_for_publish(timeout=8)
    if not info.is_published(): raise TimeoutError('MQTT PUBACK fehlt.')


def main():
    import paho.mqtt.client as mqtt
    init(); inbox=queue.Queue(); clients=[]
    host=os.getenv('MQTT_HOST','127.0.0.1'); port=int(os.getenv('MQTT_PORT','1883'))
    topic=os.getenv('MQTT_TOPIC',TOPIC)
    tb_host=os.getenv('TB_HOST',''); token=os.getenv('TB_TOKEN','')
    if bool(tb_host)!=bool(token): raise SystemExit('TB_HOST und TB_TOKEN gemeinsam setzen.')

    def connect(h,p,user=None,password=None,tls=False,subscribe=None):
        ready=Event(); client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id='smsd-'+uuid4().hex[:16],protocol=mqtt.MQTTv311)
        clients.append(client)
        if user: client.username_pw_set(user,password)
        if tls: client.tls_set(ca_certs=os.getenv('MQTT_CA_FILE') or None)
        def on_connect(c,u,flags,reason,properties):
            if reason.is_failure:
                print('MQTT-Verbindung abgelehnt:',reason,flush=True);return
            if subscribe: c.subscribe(subscribe,qos=1)
            else: ready.set()
        def on_subscribe(c,u,mid,reasons,properties):
            if reasons and not any(r.is_failure for r in reasons): ready.set()
        def on_disconnect(c,u,flags,reason,properties): ready.clear()
        client.on_connect=on_connect;client.on_subscribe=on_subscribe;client.on_disconnect=on_disconnect
        if subscribe: client.on_message=lambda c,u,m: inbox.put(m.payload) if m.topic==subscribe else None
        client.connect(h,p,keepalive=30);client.loop_start()
        if not ready.wait(10): raise TimeoutError('MQTT-Verbindung/Subscription nicht bereit.')
        return client,ready

    def cycle():
        username=os.getenv('MQTT_USER'); password=os.getenv('MQTT_PASSWORD'); tls=os.getenv('MQTT_TLS','0')=='1'
        sub,sready=connect(host,port,username,password,tls,topic)
        pub,pready=connect(host,port,username,password,tls)
        tb=None; tready=None
        if tb_host:
            tb_tls=os.getenv('TB_TLS','1')=='1'
            tb,tready=connect(tb_host,int(os.getenv('TB_PORT','8883' if tb_tls else '1883')),token,tls=tb_tls)
        print('MQTT bereit. ThingsBoard:', 'konfiguriert' if tb else 'nicht konfiguriert',flush=True)
        def send_tb(data):
            if not tready.is_set(): raise RuntimeError('ThingsBoard nicht verbunden.')
            publish(tb,TB_TOPIC,data)
        while True:
            if not sready.is_set() or not pready.is_set(): raise RuntimeError('Lokaler Broker getrennt.')
            for row in reversed(records()):
                done=('thingsboard_synced',) if tb else ('broker_received','thingsboard_synced')
                if row['sync_status'] in done: continue
                aid=row['attempt_id']
                try:
                    publish(pub,topic,event_for(row))
                    deadline=time.monotonic()+10
                    while time.monotonic()<deadline:
                        raw=inbox.get(timeout=max(0.01,deadline-time.monotonic()))
                        try: event=json.loads(raw); status=handle_event(event,send_tb if tb else None)
                        except (ValueError,TypeError,KeyError) as e:
                            print('Ungültiges Ereignis verworfen:',e,flush=True);continue
                        if event['event_id']==aid:
                            print(aid,status,flush=True);break
                    else: raise TimeoutError('Kein verifizierter Empfang.')
                except Exception as e:
                    mark_sync(aid,'retry',type(e).__name__);print('Wiederholung nötig:',type(e).__name__,flush=True);raise
            # Doppelte Nachrichten nach Abschluss werden verifiziert und ohne erneutes Zählen ignoriert.
            # 已完成后的重复消息被校验，不重复统计。
            try:
                raw=inbox.get(timeout=2)
                try: handle_event(json.loads(raw),send_tb if tb else None)
                except (ValueError,TypeError,KeyError) as e: print('Ungültiges Ereignis:',e,flush=True)
            except queue.Empty: pass
    while True:
        try: cycle()
        except KeyboardInterrupt: break
        except Exception as e: print('Verbindung/Sync fehlgeschlagen:',type(e).__name__,'– erneuter Versuch in 5 s',flush=True)
        finally:
            for c in clients:
                c.disconnect();c.loop_stop()
            clients.clear()
            while not inbox.empty():
                try: inbox.get_nowait()
                except queue.Empty: break
        try: time.sleep(5)
        except KeyboardInterrupt: break

if __name__=='__main__': main()
