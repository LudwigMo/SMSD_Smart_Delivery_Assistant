"""Reproduzierbare lokale Tests; KI-Unterstützung: ChatGPT. / 可复现本地测试。"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import storage
from sihan_service import Workflow, init, records, metrics, decode_qr
from iot_bridge import event_for, handle_event, verify_event

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.original=storage.DB_FILE;storage.DB_FILE=Path(self.tmp.name)/'test.db';init();self.flow=Workflow()
    def tearDown(self):
        storage.DB_FILE=self.original;self.tmp.cleanup()
    def attempt(self,pid,home,accessible,status,reason=''):
        a=self.flow.start(pid);self.flow.situation(a,home,accessible);self.assertTrue(self.flow.confirm(a,status,reason));return a
    def test_p001(self):
        self.attempt('P001',True,None,'DELIVERED');self.assertEqual(metrics(records())['successful_count'],1)
    def test_p002(self):
        a=self.flow.start('P002');aid=a['attempt_id'];started=a['started_at'];self.assertEqual(self.flow.situation(a,False)['action'],'CHECK_LOCATION');self.assertEqual(len(records()),0);self.flow.situation(a,False,True);self.assertEqual(aid,a['attempt_id']);self.assertEqual(started,a['started_at']);self.assertTrue(self.flow.confirm(a,'DELIVERED_TO_SAFE_PLACE'));self.assertFalse(self.flow.confirm(a,'DELIVERED_TO_SAFE_PLACE'));self.assertEqual(len(records()),1);self.assertEqual(len(Workflow().attempts),0);init();self.assertEqual(len(records()),1)
    def test_p003(self):
        a=self.flow.start('P003');self.flow.situation(a,False);self.assertRaises(ValueError,self.flow.confirm,a,'DELIVERED');self.assertRaises(ValueError,self.flow.confirm,a,'NOT_DELIVERED','');self.assertEqual(len(records()),0);self.assertTrue(self.flow.confirm(a,'NOT_DELIVERED','Keine Genehmigung'))
    def test_p004(self):
        self.attempt('P004',False,False,'NOT_DELIVERED','Ort nicht zugänglich');self.assertEqual(metrics(records())['failed_count'],1)
    def test_p005(self):
        a=self.flow.start('P005');self.assertEqual(self.flow.situation(a,False)['action'],'CHECK_DATA');self.assertRaises(ValueError,self.flow.confirm,a,'NOT_DELIVERED','Daten fehlen');self.assertFalse(records())
    def test_unknown(self):
        self.assertRaises(ValueError,self.flow.start,'P999');self.assertFalse(records())
    def test_qr(self):
        root=Path(__file__).resolve().parents[1]/'data'/'qr'
        for pid in ('P001','P002','P003','P004','P005'):
            self.assertEqual(decode_qr((root/f'{pid}.png').read_bytes()),pid)
        self.assertRaises(ValueError,decode_qr,b'not an image')
    def test_mqtt_logic_no_network(self):
        self.attempt('P001',True,None,'DELIVERED');event=json.loads(json.dumps(event_for(records()[0])));self.assertEqual(handle_event(event),'broker_received');mock=Mock();self.assertEqual(handle_event(event,mock),'thingsboard_synced');self.assertEqual(handle_event(event,mock),'thingsboard_synced');mock.assert_called_once();payload=mock.call_args.args[0];self.assertEqual(payload['attempt_count'],1);self.assertNotIn('recipient_name',payload);self.assertNotIn('address',payload);self.assertEqual(len(records()),1)
    def test_retry(self):
        self.attempt('P001',True,None,'DELIVERED');event=event_for(records()[0]);mock=Mock(side_effect=RuntimeError('offline'));self.assertRaises(RuntimeError,handle_event,event,mock);self.assertEqual(records()[0]['sync_status'],'pending');self.assertEqual(handle_event(event,Mock()),'thingsboard_synced')
    def test_tampering(self):
        self.attempt('P001',True,None,'DELIVERED');event=event_for(records()[0]);event['attempt']['package_id']='P999';self.assertRaises(ValueError,verify_event,event,records());self.assertEqual(len(records()),1)

if __name__=='__main__':unittest.main()
