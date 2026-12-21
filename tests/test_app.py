import pytest
from fastapi.testclient import TestClient
from app.main import app
@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('FLIPFLOW_DB',str(tmp_path/'test.db'))
    return TestClient(app)
D=dict(purchase=3500,materials=2500,other=1000,sale=22500,hours=4,wage=2000)
def test_math(client):
    assert client.post('/api/analyze',json=D).json()==dict(cost=7000,profit=15500,margin=68.89,hourly=3875,after_labor=7500)
def test_zero(client):
    r=client.post('/api/analyze',json=dict(D,sale=0,hours=0)).json();assert r['margin'] is None and r['hourly'] is None and r['profit']==-7000
@pytest.mark.parametrize('field,value',[('purchase',-1),('sale',1.5),('hours',-1)])
def test_invalid(client,field,value): assert client.post('/api/analyze',json=dict(D,**{field:value})).status_code==422
def test_crud(client):
    item=dict(D,name='Dresser',status='Sourced');r=client.post('/api/items',json=item);assert r.status_code==201;i=r.json()['id'];assert client.get('/api/items').json()[0]['name']=='Dresser';assert client.put(f'/api/items/{i}',json=dict(item,status='Sold')).status_code==200;assert client.get('/api/items').json()[0]['status']=='Sold';assert client.delete(f'/api/items/{i}').status_code==200;assert client.get('/api/items').json()==[];assert client.delete(f'/api/items/{i}').status_code==404
def test_static(client):
    for p in ['/','/app.js','/studio.js','/style.css','/docs']: assert client.get(p).status_code==200

def test_upgrade_preserves_legacy(client, monkeypatch):
    import sqlite3, os
    with sqlite3.connect(os.environ['FLIPFLOW_DB']) as c:
        c.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL, purchase INTEGER NOT NULL, materials INTEGER NOT NULL, other INTEGER NOT NULL, sale INTEGER NOT NULL, hours REAL NOT NULL, notes TEXT NOT NULL)')
        c.execute("INSERT INTO items VALUES (42,'Legacy dresser','Sourced',100,200,300,1000,2,'keep me')")
    assert client.get('/api/items').json()[0]['notes']=='keep me'
    assert client.patch('/api/items/42/stage',json={'status':'Listed'}).status_code==200
    item=client.get('/api/items').json()[0]
    assert item['status']=='Listed' and item['purchase']==100 and item['id']==42
    assert client.patch('/api/items/42/stage',json={'status':'invalid'}).status_code==422
    assert client.patch('/api/items/99/stage',json={'status':'Listed'}).status_code==404

def test_photos(client):
    import base64
    data='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII='
    id=client.post('/api/items',json=dict(D,name='Table')).json()['id']
    for kind in ['before','after']:
        assert client.put(f'/api/items/{id}/photos/{kind}',json={'data':data}).status_code==200
    assert client.get(f'/api/items/{id}/photos').json()=={'before':data,'after':data}
    assert client.put(f'/api/items/{id}/photos/before',json={'data':'data:text/html;base64,AAAA'}).status_code==422
    assert client.delete(f'/api/items/{id}').status_code==200
    assert client.get(f'/api/items/{id}/photos').status_code==404
    new=client.post('/api/items',json=dict(D,name='New')).json()['id']
    assert client.get(f'/api/items/{new}/photos').json()=={}


def test_photo_validation_and_replacement(client):
    import base64
    png = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII='
    item = client.post('/api/items', json=dict(D,name='Chair')).json()['id']
    url = f'/api/items/{item}/photos/before'
    assert client.put(url,json={'data':png}).status_code == 200
    for invalid in ['data:image/png;base64,!!!!','data:image/png;base64,AAAA','data:image/png;base64,'+base64.b64encode(b'\x89PNG\r\n\x1a\n'+b'x'*2000000).decode()]:
        assert client.put(url,json={'data':invalid}).status_code == 422
    assert client.get(f'/api/items/{item}/photos').json() == {'before':png}
    assert client.put('/api/items/999/photos/before',json={'data':png}).status_code == 404
    assert client.put(f'/api/items/{item}/photos/invalid',json={'data':png}).status_code == 422
    replacement = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/w8AAgMBApWl9ZkAAAAASUVORK5CYII='
    assert client.put(url,json={'data':replacement}).status_code == 200
    assert client.get(f'/api/items/{item}/photos').json() == {'before':replacement}
