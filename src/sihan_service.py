"""Lokale Integrationsschicht; KI-Unterstützung: ChatGPT. / 本地集成层，AI辅助。"""
from datetime import datetime, timezone
from uuid import uuid4
import sqlite3
from contextlib import closing
from threading import RLock

import storage
from main import load_packages
from delivery_rules import get_delivery_recommendation

SUCCESS = {'HAND_TO_RECIPIENT': 'DELIVERED', 'PLACE_AT_AUTHORIZED_LOCATION': 'DELIVERED_TO_SAFE_PLACE'}
FIELDS = ('attempt_id','package_id','started_at','confirmed_at','recommended_action','actual_status','failure_reason')
LOCK = RLock()


def now():
    return datetime.now(timezone.utc).isoformat()


def init():
    storage.init_database()
    with closing(sqlite3.connect(storage.DB_FILE)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS iot_sync (attempt_id TEXT PRIMARY KEY, status TEXT NOT NULL, updated_at TEXT NOT NULL, detail TEXT NOT NULL)')


def records():
    with closing(sqlite3.connect(storage.DB_FILE)) as db:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute('SELECT a.*, COALESCE(s.status, \'pending\') AS sync_status FROM delivery_attempts a LEFT JOIN iot_sync s USING(attempt_id) ORDER BY a.confirmed_at DESC, a.attempt_id')]


def mark_sync(attempt_id, status, detail=''):
    with closing(sqlite3.connect(storage.DB_FILE)) as db, db:
        db.execute('INSERT INTO iot_sync VALUES (?,?,?,?) ON CONFLICT(attempt_id) DO UPDATE SET status=excluded.status,updated_at=excluded.updated_at,detail=excluded.detail', (attempt_id,status,now(),detail[:500]))


def metrics(rows):
    count = len(rows)
    success = sum(r['actual_status'] in SUCCESS.values() for r in rows)
    failed = sum(r['actual_status'] == 'NOT_DELIVERED' for r in rows)
    durations = [(datetime.fromisoformat(r['confirmed_at'])-datetime.fromisoformat(r['started_at'])).total_seconds() for r in rows]
    return dict(attempt_count=count, successful_count=success, failed_count=failed, success_rate=round(100*success/count,2) if count else 0, mean_duration_s=round(sum(durations)/count,2) if count else 0)


def decode_qr(data):
    """Dekodiert ein QR-Bild, keine Texterkennung. / 真实二维码解码，不是文字识别。"""
    import cv2
    import numpy as np
    img = cv2.imdecode(np.frombuffer(data,dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError('Kein lesbares Bild.')
    if img.size > 20_000_000:
        raise ValueError('Bild zu groß.')
    value, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    if not value:
        raise ValueError('Kein lesbarer QR-Code. Bitte erneut versuchen.')
    value = value.strip().upper()
    if value not in load_packages():
        raise ValueError('QR-Code enthält keine bekannte Paketnummer.')
    return value


class Workflow:
    """Ein Versuch behält UUID und UTC-Startzeit. / 每次尝试保留UUID与UTC起始时间。"""
    def __init__(self):
        self.attempts = {}

    def start(self, package_id):
        package = load_packages().get(package_id.strip().upper())
        if package is None:
            raise ValueError(get_delivery_recommendation(None,False)['message'])
        a = dict(attempt_id=str(uuid4()), package=package, started_at=now(), recipient_home=None, accessible=None, result=None, saved=None)
        with LOCK:
            self.attempts[a['attempt_id']] = a
        return a

    def situation(self, a, home, accessible=None):
        with LOCK:
            if a['saved'] is not None:
                raise ValueError('Versuch bereits abgeschlossen.')
            if type(home) is not bool or (accessible is not None and type(accessible) is not bool):
                raise ValueError('Bitte Situation eindeutig auswählen.')
            a['recipient_home'] = home
            a['accessible'] = accessible
            a['result'] = get_delivery_recommendation(a['package'],home,accessible)
            return a['result']

    def confirm(self, a, status, reason=''):
        with LOCK:
            if a['saved'] is not None:
                return False
            action = (a['result'] or {}).get('action')
            if action not in (*SUCCESS, 'REDELIVERY'):
                raise ValueError('Diese Empfehlung darf nicht abgeschlossen werden.')
            if status != 'NOT_DELIVERED' and status != SUCCESS.get(action):
                raise ValueError('Ergebnis passt nicht zur Empfehlung.')
            payload = dict(attempt_id=a['attempt_id'],package_id=a['package']['package_id'],started_at=a['started_at'],confirmed_at=now(),recommended_action=action,actual_status=status,failure_reason=reason.strip() if status=='NOT_DELIVERED' else None)
            inserted = storage.save_attempt(**payload)
            a['saved'] = payload
            return inserted
