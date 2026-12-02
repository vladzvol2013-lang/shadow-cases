import json, os, random, sqlite3, hashlib, secrets
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE=Path(__file__).parent
DATA=json.loads((BASE/'app_data.json').read_text(encoding='utf-8'))
CASES=DATA['cases']; PROMOS=DATA['PROMOCODES']
DB=Path(os.getenv('DATABASE_PATH', str(BASE/'shadow_cases.db')))
app=FastAPI(title='SHADOW CASES')
app.mount('/static',StaticFiles(directory=BASE/'static'),name='static')

def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
 with conn() as c:
  c.execute('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE COLLATE NOCASE, salt TEXT, password_hash TEXT, balance INTEGER NOT NULL DEFAULT 1500, inventory TEXT NOT NULL DEFAULT '[]', used_promos TEXT NOT NULL DEFAULT '[]', sound INTEGER NOT NULL DEFAULT 1)''')
  c.execute('''CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id))''')
init_db()

def pw_hash(pw,salt): return hashlib.pbkdf2_hmac('sha256',pw.encode(),salt.encode(),240000).hex()
def user_for(request):
 token=request.cookies.get('sc_session')
 if not token: raise HTTPException(401,'Войди в аккаунт')
 with conn() as c: row=c.execute('SELECT u.* FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=?',(token,)).fetchone()
 if not row: raise HTTPException(401,'Сессия истекла')
 return row

def state(u):
 inv=json.loads(u['inventory']); return {'username':u['username'],'balance':u['balance'],'inventory':inv,'used_promos':json.loads(u['used_promos']),'sound':bool(u['sound']),'cases':{k:{'price':v['price'],'icon':v['icon'],'skins':v['skins']} for k,v in CASES.items()}}
def save(u, balance=None, inventory=None, promos=None, sound=None):
 with conn() as c:
  c.execute('UPDATE users SET balance=?,inventory=?,used_promos=?,sound=? WHERE id=?',(u['balance'] if balance is None else balance,json.dumps(json.loads(u['inventory']) if inventory is None else inventory,ensure_ascii=False),json.dumps(json.loads(u['used_promos']) if promos is None else promos,ensure_ascii=False),u['sound'] if sound is None else int(sound),u['id']))

def weighted(case):
 skins=case['skins']; return list(random.choices(skins,weights=[s[3] for s in skins],k=1)[0])
class Credentials(BaseModel): username:str=Field(min_length=3,max_length=24); password:str=Field(min_length=6,max_length=128)
class OpenReq(BaseModel): case:str; count:int=Field(default=1,ge=1,le=10)
class IndexReq(BaseModel): index:int=Field(ge=0)
class UpgradeReq(BaseModel): index:int=Field(ge=0); target:str; extra:int=Field(default=0,ge=0)
class PromoReq(BaseModel): code:str
class ContractReq(BaseModel): indices:list[int]
class BattleReq(BaseModel): case:str; rounds:int=Field(ge=1,le=10)
class SoundReq(BaseModel): enabled:bool

@app.get('/')
def home(): return FileResponse(BASE/'static'/'index.html')
@app.get('/api/me')
def me(request:Request): return state(user_for(request))
@app.post('/api/register')
def register(data:Credentials,response:Response):
 username=data.username.strip()
 if not username or any(ch.isspace() for ch in username): raise HTTPException(400,'Логин без пробелов')
 salt=secrets.token_hex(16)
 try:
  with conn() as c: c.execute('INSERT INTO users(username,salt,password_hash) VALUES(?,?,?)',(username,salt,pw_hash(data.password,salt)))
 except sqlite3.IntegrityError: raise HTTPException(409,'Этот логин уже занят')
 return login_user(username,data.password,response)
def login_user(username,password,response):
 with conn() as c:
  u=c.execute('SELECT * FROM users WHERE username=? COLLATE NOCASE',(username,)).fetchone()
  if not u or not secrets.compare_digest(pw_hash(password,u['salt']),u['password_hash']): raise HTTPException(401,'Неверный логин или пароль')
  token=secrets.token_urlsafe(36); c.execute('INSERT INTO sessions(token,user_id) VALUES(?,?)',(token,u['id']))
 response.set_cookie('sc_session',token,httponly=True,samesite='lax',secure=os.getenv('COOKIE_SECURE','0')=='1',max_age=60*60*24*30)
 return state(u)
@app.post('/api/login')
def login(data:Credentials,response:Response): return login_user(data.username.strip(),data.password,response)
@app.post('/api/logout')
def logout(request:Request,response:Response):
 token=request.cookies.get('sc_session')
 if token:
  with conn() as c: c.execute('DELETE FROM sessions WHERE token=?',(token,))
 response.delete_cookie('sc_session'); return {'ok':True}
@app.post('/api/open')
def open_case(data:OpenReq,request:Request):
 u=user_for(request); case=CASES.get(data.case)
 if not case: raise HTTPException(404,'Кейс не найден')
 cost=case['price']*data.count
 if u['balance']<cost: raise HTTPException(400,'Не хватает монет')
 inv=json.loads(u['inventory']); drops=[weighted(case) for _ in range(data.count)]
 inv.extend(drops); save(u,balance=u['balance']-cost,inventory=inv)
 return {'drops':drops,'state':fresh_state(u['id'])}
def fresh_state(uid):
 with conn() as c: u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
 return state(u)
@app.post('/api/sell')
def sell(data:IndexReq,request:Request):
 u=user_for(request); inv=json.loads(u['inventory'])
 if data.index>=len(inv): raise HTTPException(400,'Предмет не найден')
 item=inv.pop(data.index); amount=int(item[2]*.9); save(u,balance=u['balance']+amount,inventory=inv)
 return {'sold':item,'earned':amount,'state':fresh_state(u['id'])}
@app.post('/api/sell-all')
def sell_all(request:Request):
 u=user_for(request); inv=json.loads(u['inventory']); amount=sum(int(x[2]*.9) for x in inv)
 save(u,balance=u['balance']+amount,inventory=[]); return {'earned':amount,'state':fresh_state(u['id'])}
@app.post('/api/upgrade')
def upgrade(data:UpgradeReq,request:Request):
 u=user_for(request); inv=json.loads(u['inventory'])
 if data.index>=len(inv): raise HTTPException(400,'Предмет не найден')
 src=inv[data.index]; mystery=data.target=='❓ СЕКРЕТНЫЙ x3'
 if mystery: chance=12.0; target=None
 else:
  targets={}
  for c in CASES.values():
   for s in c['skins']:
    if s[0] not in targets or s[2]>targets[s[0]][2]: targets[s[0]]=s
  target=targets.get(data.target)
  if not target or target[2]<=src[2]: raise HTTPException(400,'Цель должна быть дороже исходного предмета')
  if data.extra>u['balance']: raise HTTPException(400,'Недостаточно монет')
  chance=min(90.0,(src[2]+data.extra)/target[2]*75)
 won=random.random()*100<chance
 inv.pop(data.index); bal=u['balance']-(0 if mystery else data.extra)
 if won:
  if mystery: inv.append([f"[x3] {src[0].replace('[x3] ','')}",src[1],src[2]*3,src[3]])
  else: inv.append(list(target))
 save(u,balance=bal,inventory=inv)
 return {'won':won,'chance':chance,'reward':inv[-1] if won else None,'state':fresh_state(u['id'])}
@app.post('/api/promo')
def promo(data:PromoReq,request:Request):
 u=user_for(request); code=data.code.strip().upper(); used=json.loads(u['used_promos'])
 if code not in PROMOS: raise HTTPException(400,'Неверный промокод')
 if code in used: raise HTTPException(400,'Этот промокод уже активирован')
 reward=PROMOS[code]; inv=json.loads(u['inventory']); bal=u['balance']
 if reward['type']=='coins': bal+=reward['value']
 else: inv.append(list(reward['value']))
 used.append(code); save(u,balance=bal,inventory=inv,promos=used)
 return {'message':reward['desc'],'state':fresh_state(u['id'])}
@app.post('/api/contract')
def contract(data:ContractReq,request:Request):
 u=user_for(request); inv=json.loads(u['inventory']); ids=data.indices
 if len(ids) not in (5,10) or len(set(ids))!=len(ids) or any(i<0 or i>=len(inv) for i in ids): raise HTTPException(400,'Выбери ровно 5 или 10 разных предметов')
 chosen=[inv[i] for i in ids]; rarity=chosen[0][1]
 order=['Обычный','Необычный','Редкий','Эпический','Легендарный']
 if rarity=='Легендарный' or any(x[1]!=rarity for x in chosen): raise HTTPException(400,'Нужны предметы одной редкости; легендарные запрещены')
 next_r=order[order.index(rarity)+1]; target_value=sum(x[2] for x in chosen)*(1.15 if len(ids)==10 else 1.05)
 candidates={}
 for c in CASES.values():
  for s in c['skins']:
   if s[1]==next_r and (s[0] not in candidates or s[2]>candidates[s[0]][2]): candidates[s[0]]=s
 pool=sorted(candidates.values(),key=lambda x:abs(x[2]-target_value))[:3]
 if not pool: raise HTTPException(400,'Нет наград следующей редкости')
 reward=list(random.choice(pool))
 for i in sorted(ids,reverse=True): inv.pop(i)
 inv.append(reward); save(u,inventory=inv)
 return {'reward':reward,'target_value':round(target_value),'state':fresh_state(u['id'])}
@app.post('/api/battle')
def battle(data:BattleReq,request:Request):
 u=user_for(request); case=CASES.get(data.case)
 if not case: raise HTTPException(404,'Кейс не найден')
 cost=case['price']*data.rounds
 if u['balance']<cost: raise HTTPException(400,'Не хватает монет на ставку')
 player=[weighted(case) for _ in range(data.rounds)]; bot=[weighted(case) for _ in range(data.rounds)]
 ps=sum(x[2] for x in player); bs=sum(x[2] for x in bot); bal=u['balance']-cost
 if ps>bs: bal+=cost*2; outcome='Победа! Ставка удвоена.'
 elif ps==bs: bal+=cost; outcome='Ничья! Ставка возвращена.'
 else: outcome='Поражение. Бот выиграл.'
 save(u,balance=bal)
 return {'player':player,'bot':bot,'player_total':ps,'bot_total':bs,'outcome':outcome,'state':fresh_state(u['id'])}
@app.get('/api/leaderboard')
def leaderboard(request:Request):
 user_for(request)
 with conn() as c: users=c.execute('SELECT username,balance,inventory FROM users').fetchall()
 rows=[]
 for x in users:
  inv=json.loads(x['inventory']); value=sum(int(i[2]) for i in inv)
  rows.append({'username':x['username'],'balance':x['balance'],'inventory_value':value,'items':len(inv),'total':x['balance']+value})
 return sorted(rows,key=lambda x:x['total'],reverse=True)[:50]
@app.post('/api/sound')
def sound(data:SoundReq,request:Request):
 u=user_for(request); save(u,sound=data.enabled); return {'sound':data.enabled}
