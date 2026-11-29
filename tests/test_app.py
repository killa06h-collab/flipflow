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
    for p in ['/','/app.js','/style.css','/docs']: assert client.get(p).status_code==200
