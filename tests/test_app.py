import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server, csv, pytest, threading, urllib.request, json
@pytest.fixture
def db(tmp_path,monkeypatch):
 monkeypatch.setattr(server,'DB',tmp_path/'test.db');server.init()
 with open(server.ROOT/'data/demo.csv') as f:server.add(list(csv.DictReader(f)))
def test_demo(db):
 s=server.state();assert len(s['reports'])==10 and len(s['incidents'])==7;assert sum(r['urgent'] for r in s['reports'])==1
 def dummy():pass
def test_single(tmp_path,monkeypatch):
 monkeypatch.setattr(server,'DB',tmp_path/'one.db');server.init();server.add([dict(id='a',building='A',unit='101',timestamp='2026-12-01',text='water gone')]);assert len(server.state()['incidents'])==1
def test_duplicate(db):
 with pytest.raises(Exception):server.add([server.state()['reports'][0]])
 assert len(server.state()['reports'])==10
def test_offline(monkeypatch):
 monkeypatch.delenv('GEMINI_API_KEY',raising=False);assert server.gemini('water')['mode']=='offline'
def test_http(db):
 h=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);t=threading.Thread(target=h.serve_forever,daemon=True);t.start();url='http://127.0.0.1:'+str(h.server_port)
 try:
  assert b'Sentinel' in urllib.request.urlopen(url).read();s=json.load(urllib.request.urlopen(url+'/api/state'));k=s['incidents'][0]['key'];req=urllib.request.Request(url+'/api/decision',data=json.dumps(dict(key=k,status='Resolved',note='checked')).encode(),headers={'Content-Type':'application/json'});assert json.load(urllib.request.urlopen(req))['ok'];assert any(i['status']=='Resolved' for i in json.load(urllib.request.urlopen(url+'/api/state'))['incidents']);assert json.load(urllib.request.urlopen(url+'/api/evaluation'))['reports']==156
 finally:h.shutdown();h.server_close()

def test_invalid_timestamp(db):
 r=dict(id='bad',building='A',unit='101',timestamp='NaT',text='water')
 with pytest.raises(ValueError):server.add([r])
 assert len(server.state()['reports'])==10

def test_atomic_replace(db):
 r=dict(id='same',building='A',unit='101',timestamp='2026-12-01',text='water')
 with pytest.raises(Exception):server.add([r,r],replace=True)
 assert len(server.state()['reports'])==10

def test_urgent_first(db):
 assert server.state()['incidents'][0]['priority']=='Immediate human review'

def test_null_input(db):
 with pytest.raises(ValueError):server.add([dict(id='bad',building=None,unit='101',timestamp='2026-12-01',text='water')])

def test_id_collision(tmp_path,monkeypatch):
 monkeypatch.setattr(server,'DB',tmp_path/'ids.db');server.init()
 server.add([dict(id=i,building='A',unit=u,timestamp='2026-12-01',text='water pressure low') for i,u in [('a, b','101'),('a','102'),('b','202')]])
 s=server.state();assert len(s['incidents'])==2;assert len({i['key'] for i in s['incidents']})==2
