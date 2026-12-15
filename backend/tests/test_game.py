import os,tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
os.environ['DATABASE_URL']='sqlite:///'+str(Path(tempfile.mkdtemp())/'game.db')
os.environ["OPENAI_API_KEY"]=""
from app.main import app,Base,engine
@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        r=c.post("/api/auth/register",json={"username":"tester","password":"test-password","display_name":"Tester"})
        assert r.status_code==200,r.text
        c.headers.update({"Authorization":"Bearer "+r.json()["token"]})
        from sqlalchemy.orm import Session
        from app.models.game import Game
        with Session(engine) as session,session.begin(): session.get(Game,1).seed=42
        yield c

def post(c,path,**data):
    r=c.post('/api/'+path,json=data); assert r.status_code==200,r.text;return r.json()
def get(c,path):
    r=c.get('/api/'+path);assert r.status_code==200,r.text;return r.json()
def test_cash_and_stock(client):
    c=client
    post(c,'purchase',product_id=1,quantity=50)
    post(c,'sale',product_id=1,quantity=30)
    post(c,'withdraw',amount=2000)
    st=get(c,'state')['stores'][0]
    assert st['cash']==99000 and st['items'][0]['quantity']==20
    assert st['totals']['profit']==3000 and st['totals']['withdrawn']==2000
    assert get(c,'audit')['ok']
    assert c.post('/api/sale',json={'product_id':1,'quantity':21}).status_code==400
    assert get(c,'state')['stores'][0]['cash']==99000

def test_automation_and_adaptation(client):
    c=client
    post(c,'rule',product_id=1,minimum=5,target=30,adaptive=True)
    post(c,'automation/run')
    assert get(c,'state')['stores'][0]['items'][0]['quantity']==30
    post(c,'simulate',days=7)
    state=get(c,'state'); assert state['day']==8 and state['signals'] and state['automation']
    s=next(x for x in state['signals'] if x['kind']=='update')
    assert s['new']==pytest.approx((1-s['alpha'])*s['old']+s['alpha']*s['requested'],abs=.0001)
    count=get(c,'operations')['total'];post(c,'adaptation/reset')
    assert get(c,'state')['stores'][0]['items'][0]['forecast']==12
    assert get(c,'operations')['total']==count and get(c,'audit')['ok']

def test_insufficient_funds_and_capacity(client):
    c=client
    assert c.post('/api/purchase',json={'product_id':1,'quantity':201}).status_code==400
    post(c,'withdraw',amount=99900)
    assert c.post('/api/purchase',json={'product_id':2,'quantity':1}).status_code==400
    post(c,'rule',product_id=2,minimum=5,target=30)
    post(c,'automation/run'); assert get(c,'state')['automation'][0]['status']=='skipped'
    assert get(c,'audit')['ok']

def test_bulk_and_growth(client):
    c=client
    for p in get(c,'state')['stores'][0]['items']:
        post(c,'rule',product_id=p['id'],minimum=5,target=20,adaptive=True)
    post(c,'simulate',days=90)
    s=get(c,'state'); assert s['totals']['operations']>1000
    assert s['stores'][0]['cash']>=s['upgrade_cost'],s['stores'][0]['cash']
    post(c,'expand'); s=get(c,'state');assert s['stage']==2 and len(s['stores'][0]['items'])==12
    for p in s['stores'][0]['items']:
        post(c,'rule',product_id=p['id'],minimum=10,target=50,adaptive=True)
    post(c,'simulate',days=90)
    s=get(c,'state'); assert s['stores'][0]['cash']>=s['branch_cost']+s['branch_reserve'],s['stores'][0]['cash']
    post(c,'expand'); assert get(c,'state')['stage']==3
    assert get(c,'audit')['ok'];o=get(c,'operations?kind=sale&size=10');assert len(o['items'])==10 and o['total']>1000
    f=get(c,'finance?start=2&end=91');assert f['closing']==f['opening']+f['cash_delta']

def test_customer_basket_and_duplicate_checkout(client):
    c=client
    queue=post(c,'customers/open',store_id=1)['orders']
    assert len(queue)>1 and any(len(o['items'])>1 for o in queue)
    assert post(c,'customers/open',store_id=1)['orders']==queue
    order=next(o for o in queue if len(o['items'])>1)
    before=get(c,'state')['stores'][0]
    assert c.post('/api/customers/checkout',json={'store_id':1,'order_id':order['id']}).status_code==400
    assert get(c,'state')['stores'][0]['cash']==before['cash']
    for row in order['items']:
        post(c,'purchase',product_id=row['product_id'],quantity=row['quantity'])
    before=get(c,'state')['stores'][0]
    post(c,'customers/checkout',store_id=1,order_id=order['id'])
    after=get(c,'state')['stores'][0]
    assert after['cash']==before['cash']+order['total']
    assert c.post('/api/customers/checkout',json={'store_id':1,'order_id':order['id']}).status_code==400
    assert get(c,'audit')['ok']
    assert next(o for o in get(c,'customers?store_id=1')['orders'] if o['id']==order['id'])['status']=='served'

def test_customer_day_closure_no_duplicate_demand(client):
    c=client
    queue=post(c,'customers/open',store_id=1)['orders']
    order=queue[0]
    post(c,'customers/reject',store_id=1,order_id=order['id'])
    assert next(o for o in get(c,'customers?store_id=1')['orders'] if o['id']==order['id'])['status']=='rejected'
    post(c,'simulate',days=1)
    d=get(c,'state'); assert d['day']==2 and get(c,'audit')['ok']
    for item in d['stores'][0]['items']:
        expected=sum(line['quantity'] for o in queue for line in o['items'] if line['product_id']==item['id'])
        signal=next(s for s in d['signals'] if s['product']==item['name'])
        assert signal['requested']==expected
    assert get(c,'customers?store_id=1')['orders']==[]

def test_replenish_queue_until_next_day(client):
    c=client
    queue=post(c,'customers/open',store_id=1)
    first_ids={o['id'] for o in queue['orders']}
    assert queue['wave']==1
    for wave in (1,2,3):
        waiting=[o for o in queue['orders'] if o['status']=='waiting']
        assert waiting and all(o['wave']==wave for o in waiting)
        for o in waiting:
            queue=post(c,'customers/reject',store_id=1,order_id=o['id'])
        assert queue['wave']==min(wave+1,3)
    assert not any(o['status']=='waiting' for o in queue['orders'])
    assert post(c,'customers/open',store_id=1)==queue
    post(c,'simulate',days=1)
    fresh=post(c,'customers/open',store_id=1)
    assert fresh['day']==2 and fresh['wave']==1 and fresh['orders']
    assert first_ids.isdisjoint(o['id'] for o in fresh['orders'])
    assert get(c,'audit')['ok']


def test_accounts_isolated_login_profile_and_logout(client):
    c=client
    owner=c.headers['Authorization']
    sid=get(c,'state')['stores'][0]['id']
    post(c,'purchase',store_id=sid,product_id=1,quantity=15)
    q=post(c,'customers/open',store_id=sid)['orders'][0]['id']
    c.headers.pop('Authorization')
    assert c.get('/api/state').status_code==401
    r=c.post('/api/auth/register',json={'username':'other','password':'another-password','display_name':'Other'})
    assert r.status_code==200,r.text
    c.headers['Authorization']='Bearer '+r.json()['token']
    state=get(c,'state'); other_sid=state['stores'][0]['id']
    assert sid!=other_sid and state['stores'][0]['cash']==100000 and state['totals']['operations']==1
    for path,payload in [('purchase',{'store_id':sid,'product_id':1,'quantity':1}),('customers/open',{'store_id':sid}),('customers/reject',{'store_id':other_sid,'order_id':q})]:
        assert c.post('/api/'+path,json=payload).status_code in (400,404)
    assert c.get('/api/operations?store_id='+str(sid)).status_code==404
    assert get(c,'operations')['total']==1
    assert post(c,'users/me',display_name='New name')['display_name']=='New name'
    post(c,'simulate',days=1)
    assert get(c,'state')['day']==2
    post(c,'auth/logout')
    assert c.get('/api/state').status_code==401
    c.headers.pop('Authorization')
    assert c.post('/api/auth/login',json={'username':'other','password':'wrong-password'}).status_code==401
    r=c.post('/api/auth/login',json={'username':'other','password':'another-password'})
    assert r.status_code==200 and r.json()['user']['display_name']=='New name'
    c.headers['Authorization']=owner
    state=get(c,'state'); assert state['day']==1 and state['stores'][0]['items'][0]['quantity']==15 and state['totals']['operations']==2
    assert get(c,'audit')['ok']


def test_ai_dialogue_and_fallback(client,monkeypatch):
    import httpx
    from app.services import customer_ai
    monkeypatch.setenv('OPENAI_API_KEY','test-only-not-a-real-key')
    def fake_response(*args,**kwargs):
        import json
        sent=json.loads(kwargs['json']['messages'][1]['content'])
        data={'customers':[dict(id=o['id'],name='Лена',personality='Семья',greeting='Доброе утро!') for o in sent]}
        return httpx.Response(200,json={'choices':[{'message':{'content':json.dumps(data)}}]},request=httpx.Request('POST','https://example.invalid'))
    monkeypatch.setattr(customer_ai.httpx,'post',fake_response)
    queue=post(client,'customers/open',store_id=1)['orders']
    assert queue and all(o['ai_generated'] and o['greeting']=='Доброе утро!' for o in queue)
    assert all(o['items'] and all(i['quantity']>0 for i in o['items']) for o in queue)
    post(client,'simulate',days=1)
    def fail(*args,**kwargs): raise httpx.ConnectError('offline')
    monkeypatch.setattr(customer_ai.httpx,'post',fail)
    q=post(client,'customers/open',store_id=1)['orders']
    assert q and not any(o['ai_generated'] for o in q)
