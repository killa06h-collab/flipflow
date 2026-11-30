import os, sqlite3, base64, binascii
from pathlib import Path
from contextlib import contextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title='FlipFlow', version='2.1.0')
@contextmanager
def db():
    path = os.environ.get('FLIPFLOW_DB', str(Path(__file__).resolve().parent.parent / 'flipflow.db'))
    with sqlite3.connect(path) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL, purchase INTEGER NOT NULL, materials INTEGER NOT NULL, other INTEGER NOT NULL, sale INTEGER NOT NULL, hours REAL NOT NULL, notes TEXT NOT NULL)')
        conn.execute('CREATE TABLE IF NOT EXISTS photos (item_id INTEGER NOT NULL, kind TEXT NOT NULL, data TEXT NOT NULL, PRIMARY KEY(item_id,kind))')
        yield conn

class Deal(BaseModel):
    purchase: int = Field(ge=0, le=100000000)
    materials: int = Field(ge=0, le=100000000)
    other: int = Field(ge=0, le=100000000)
    sale: int = Field(ge=0, le=100000000)
    hours: float = Field(ge=0, le=100000)
    wage: int = Field(default=2000, ge=0, le=100000000)

class Item(Deal):
    name: str = Field(min_length=1,max_length=120,pattern=r'\S')
    status: Literal['Sourced','Restoring','Listed','Sold'] = 'Sourced'
    notes: str = Field(default='',max_length=2000)

def calculate(d):
    cost=d.purchase+d.materials+d.other
    profit=d.sale-cost
    return dict(cost=cost,profit=profit,margin=round(profit/d.sale*100,2) if d.sale else None,hourly=round(profit/d.hours) if d.hours else None,after_labor=profit-round(d.hours*d.wage))

@app.post('/api/analyze')
def analyze(d: Deal): return calculate(d)

@app.get('/api/items')
def items():
    with db() as c: return [dict(r) for r in c.execute('SELECT * FROM items ORDER BY id DESC')]

FIELDS='name,status,purchase,materials,other,sale,hours,notes'.split(',')
@app.post('/api/items',status_code=201)
def create(item: Item):
    with db() as c:
        cur=c.execute('INSERT INTO items ('+','.join(FIELDS)+') VALUES (?,?,?,?,?,?,?,?)',[getattr(item,k) for k in FIELDS]); return {'id':cur.lastrowid}

@app.put('/api/items/{id}')
def update(id:int,item:Item):
    with db() as c:
        cur=c.execute('UPDATE items SET '+','.join(k+'=?' for k in FIELDS)+' WHERE id=?',[getattr(item,k) for k in FIELDS]+[id])
        if not cur.rowcount: raise HTTPException(404,'Item not found')
    return {'id':id}

@app.delete('/api/items/{id}')
def delete(id:int):
    with db() as c:
        if not c.execute('DELETE FROM items WHERE id=?',(id,)).rowcount: raise HTTPException(404,'Item not found')
        c.execute('DELETE FROM photos WHERE item_id=?',(id,))
    return {'deleted':id}

class Stage(BaseModel):
    status: Literal['Sourced','Restoring','Listed','Sold']

@app.patch('/api/items/{id}/stage')
def stage(id:int, value:Stage):
    with db() as c:
        if not c.execute('UPDATE items SET status=? WHERE id=?',(value.status,id)).rowcount: raise HTTPException(404,'Item not found')
    return {'id':id}

class Photo(BaseModel):
    data: str = Field(max_length=2800000)

@app.put('/api/items/{id}/photos/{kind}')
def photo(id:int, kind:Literal['before','after'], value:Photo):
    prefix,sep,encoded=value.data.partition(',')
    try: raw=base64.b64decode(encoded,validate=True)
    except (ValueError,binascii.Error): raise HTTPException(422,'Invalid photo')
    valid=(prefix=='data:image/jpeg;base64' and raw.startswith(b'\xff\xd8\xff')) or (prefix=='data:image/png;base64' and raw.startswith(b'\x89PNG\r\n\x1a\n'))
    if not valid or len(raw)>2000000: raise HTTPException(422,'Use JPEG or PNG under 2 MB')
    with db() as c:
        if not c.execute('SELECT id FROM items WHERE id=?',(id,)).fetchone(): raise HTTPException(404,'Item not found')
        c.execute('INSERT OR REPLACE INTO photos VALUES (?,?,?)',(id,kind,value.data))
    return {'saved':kind}

@app.get('/api/items/{id}/photos')
def photos(id:int):
    with db() as c:
        if not c.execute('SELECT id FROM items WHERE id=?',(id,)).fetchone(): raise HTTPException(404,'Item not found')
        return {r['kind']:r['data'] for r in c.execute('SELECT kind,data FROM photos WHERE item_id=?',(id,))}

app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='static')
