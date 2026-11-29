import os, sqlite3
from pathlib import Path
from contextlib import contextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title='FlipFlow', version='2.0.0')
@contextmanager
def db():
    path = os.environ.get('FLIPFLOW_DB', str(Path(__file__).resolve().parent.parent / 'flipflow.db'))
    with sqlite3.connect(path) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL, purchase INTEGER NOT NULL, materials INTEGER NOT NULL, other INTEGER NOT NULL, sale INTEGER NOT NULL, hours REAL NOT NULL, notes TEXT NOT NULL)')
        try: yield conn
        finally: conn.commit()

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
    return {'deleted':id}

app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='static')
