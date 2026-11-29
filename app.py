"""Team 10 — NYC Equity Explorer. Run: python app.py (Flask required)."""
import csv, hashlib, hmac, io, json, math, os, re, secrets, sqlite3, threading, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 12 * 1024 * 1024
ROOT = Path(__file__).resolve().parent
DB = os.environ.get('EQUITY_DB', str(ROOT / 'equity10.sqlite3'))
SOURCE = 'https://data.cityofnewyork.us/resource/8ek7-jxw6.json'
FIELDS = ('indicator_id','indicator_name','domain','agency_name','dimension_category','dimension','industry','interval','period','unit','value')
LOCK = threading.Lock()
# Frozen public aggregate evidence from the original official CSV export.
# Keep the original import time; bootstrapping is not a new source retrieval.
BOOTSTRAP_ENABLED = os.environ.get('EQUITY_BOOTSTRAP', '1') != '0'
BOOTSTRAP_SOURCE_SHA256 = 'd3c2f0019f3c0466bcf247bcee407661524941f473bed93c172af44331b75d00'
BOOTSTRAP_CSV = 'indicator_id,indicator_name,domain,agency_name,dimension_category,dimension,industry,interval,period,unit,value\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2020,individual,287\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2020,individual,303\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2020,individual,61\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2020,individual,0\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2020,individual,0\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2021,individual,185\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2021,individual,218\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2021,individual,46\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2021,individual,0\n174,Accepted DHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2021,individual,0\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2020,individual,2330\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2020,individual,3210\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2020,individual,1032\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2020,individual,0\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2020,individual,0\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2021,individual,1829\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2021,individual,2705\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2021,individual,967\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2021,individual,0\n172,Accepted SCHE Applications,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2021,individual,0\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2020,pct,65.3759\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2020,pct,86.8195\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2020,pct,44.5255\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2020,pct,0\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2020,pct,0\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2021,pct,57.9937\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2021,pct,84.4961\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2021,pct,39.3162\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2021,pct,0\n175,DHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2021,pct,0\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2020,pct,67.5754\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2020,pct,88.0658\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2020,pct,56.3626\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2020,pct,0\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2020,pct,0\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,1st Quintile,,Calendar Year,2021,pct,72.3783\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,2nd Quintile,,Calendar Year,2021,pct,90.1667\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,3rd Quintile,,Calendar Year,2021,pct,59.9876\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,4th Quintile,,Calendar Year,2021,pct,0\n173,SCHE Approval %,Economic Security and Mobility,Department of Finance (DOF),Income,5th Quintile,,Calendar Year,2021,pct,0\n'

NAMES = {'accepted dhe applications':'DHE applications','accepted sche applications':'SCHE applications','dhe approval %':'DHE approval','sche approval %':'SCHE approval'}
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def db():
    c=sqlite3.connect(DB, timeout=15); c.row_factory=sqlite3.Row
    c.executescript('''CREATE TABLE IF NOT EXISTS observations (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS submissions (id TEXT PRIMARY KEY, token_hash TEXT NOT NULL, payload TEXT NOT NULL, created TEXT NOT NULL, updated TEXT NOT NULL, revision INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS revisions (id TEXT NOT NULL, revision INTEGER NOT NULL, payload TEXT NOT NULL, changed TEXT NOT NULL, PRIMARY KEY(id, revision));''')
    try:
        if BOOTSTRAP_ENABLED:
            bootstrap_if_empty(c)
    except Exception:
        c.close()
        raise
    return c

def field(x): return str(x).strip() if x is not None else ''
def clean(raw):
    # Preserve original grouping keys; do not impute missing geography or count them as citywide.
    rows={}; invalid=duplicates=conflicts=0; blocked=set()
    for r in raw:
        p={k:field(r.get(k)) for k in FIELDS}; name=p['indicator_name'].lower()
        if not ((re.search(r'\b(?:dhe|sche)\b',name) or 'disabled homeowner' in name or 'senior citizen homeowner' in name) and ('application' in name or 'approval' in name)): continue
        try:
            v=float(p['value'].replace(',','').rstrip('%')); assert math.isfinite(v) and v>=0
            assert p['indicator_id'] and p['period'] and p['unit']
            if '%' in name or 'percent' in p['unit'].lower() or '%' in p['unit']: assert v<=100
        except (ValueError,AssertionError): invalid+=1; continue
        p['raw_value']=p['value']; p['value']=v
        key=hashlib.sha256(json.dumps([p[k] for k in FIELDS[:-1]],ensure_ascii=False).encode()).hexdigest()[:32]
        if key in blocked: conflicts+=1; continue
        if key in rows:
            if rows[key]['value']==v: duplicates+=1
            else: conflicts+=2; blocked.add(key); del rows[key]
            continue
        p['id']=key; rows[key]=p
    return list(rows.values()), {'input_rows':len(raw),'retained':len(rows),'invalid':invalid,'duplicates':duplicates,'conflicting_rows_excluded':conflicts}

def bootstrap_if_empty(c):
    # Fast path for an existing snapshot; recheck under a SQLite write lock.
    # Never replace existing observations, metadata, submissions, or revisions.
    def occupied():
        return (c.execute("SELECT 1 FROM metadata WHERE key='snapshot'").fetchone()
                or c.execute('SELECT 1 FROM observations LIMIT 1').fetchone()
                or c.execute('SELECT 1 FROM submissions LIMIT 1').fetchone()
                or c.execute('SELECT 1 FROM revisions LIMIT 1').fetchone())
    if occupied():
        return
    with c:
        c.execute('BEGIN IMMEDIATE')
        if occupied():
            return
        raw = list(csv.DictReader(io.StringIO(BOOTSTRAP_CSV)))
        rows, stats = clean(raw)
        if len(rows) != 40 or {r['indicator_id'] for r in rows} != {'172','173','174','175'} or any(stats[k] for k in ('invalid','duplicates','conflicting_rows_excluded')):
            raise RuntimeError('Embedded evidence snapshot failed validation')
        meta = dict(stats, input_rows=24325, retrieved_at='2026-11-29T07:26:36+00:00',
                    source='Bundled historical EquityNYC CSV snapshot (8ek7-jxw6; originally imported 2026-11-29 UTC). Not a live refresh.',
                    source_sha256=BOOTSTRAP_SOURCE_SHA256, initialized_at=now())
        c.executemany('INSERT INTO observations VALUES (?,?)', [(r['id'],json.dumps(r)) for r in rows])
        c.execute('INSERT INTO metadata VALUES (?,?)', ('snapshot',json.dumps(meta)))

def replace(raw, provenance):
    rows, stats=clean(raw)
    if not rows: raise ValueError('No matching numeric SCHE/DHE indicators found; previous snapshot preserved.')
    with db() as c:
        c.execute('DELETE FROM observations')
        c.executemany('INSERT INTO observations VALUES (?,?)', [(r['id'],json.dumps(r)) for r in rows])
        meta={'source':provenance,'retrieved_at':now(),**stats}
        c.execute('INSERT OR REPLACE INTO metadata VALUES (?,?)',('snapshot',json.dumps(meta)))
    return meta

def fetch_source():
    raw=[]; offset=0
    while True:
        q=urllib.parse.urlencode({'$limit':5000,'$offset':offset,'$order':':id'})
        req=urllib.request.Request(SOURCE+'?'+q,headers={'User-Agent':'Team10 Equity Explorer educational project','Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=20) as resp: batch=json.load(resp)
        if not isinstance(batch,list): raise ValueError('Unexpected source response')
        raw.extend(batch)
        if len(batch)<5000: return raw
        offset+=len(batch)
        if offset>=100000: raise ValueError('Source exceeds safety limit; use CSV import')

def admin():
    key=os.environ.get('EQUITY_ADMIN_TOKEN','')
    return bool(key) and hmac.compare_digest(request.headers.get('X-Admin-Token',''),key)

def fail(msg,status=400): return jsonify(error=msg),status
@app.after_request
def headers(resp):
    resp.headers['X-Content-Type-Options']='nosniff'; resp.headers['Cache-Control']='no-store'; return resp
@app.get('/')
@app.get('/index.html')
def index(): return send_from_directory(ROOT,'index.html')
@app.get('/about.html')
def about(): return send_from_directory(ROOT,'about.html')
@app.get('/api/health')
def health(): return jsonify(ok=True,team='10',app='nyc-equity-explorer')
@app.get('/api/data')
def data():
    with db() as c:
        m=c.execute("SELECT value FROM metadata WHERE key='snapshot'").fetchone()
        rows=[json.loads(r['payload']) for r in c.execute('SELECT payload FROM observations')]
    return jsonify(team='10',app='nyc-equity-explorer',rows=rows, snapshot=json.loads(m[0]) if m else None)
@app.post('/api/refresh')
def refresh():
    if not admin(): return fail('Administrator token required',403)
    if not LOCK.acquire(False): return fail('Refresh already in progress',409)
    try: return jsonify(replace(fetch_source(),SOURCE))
    except Exception:
        app.logger.exception('Official data refresh failed')
        return fail('Source refresh failed; existing snapshot preserved. Try an official CSV export.',502)
    finally: LOCK.release()
@app.post('/api/import')
def import_csv():
    if not admin(): return fail('Administrator token required',403)
    f=request.files.get('file')
    if not f: return fail('CSV file required')
    try:
        reader=csv.DictReader(io.StringIO(f.read().decode('utf-8-sig')))
        raw=[{str(k).strip().lower().replace(' ','_'):v for k,v in r.items() if k is not None} for r in reader]
        if not raw or not set(FIELDS)<=set(raw[0]): raise ValueError('CSV must contain all 11 official fields')
        with LOCK: return jsonify(replace(raw,'Administrator-supplied CSV; verify against NYC Open Data 8ek7-jxw6'))
    except (ValueError,UnicodeError) as e: return fail(str(e))

def validate_submission(p):
    if not isinstance(p,dict): raise ValueError('JSON object required')
    out={k:field(p.get(k)) for k in ('observation_id','note','category')}
    if out['category'] not in ('data quality','interpretation','source update'): raise ValueError('Choose a valid category')
    if not 8<=len(out['note'])<=500: raise ValueError('Note must contain 8–500 characters')
    with db() as c:
        if not c.execute('SELECT 1 FROM observations WHERE id=?',(out['observation_id'],)).fetchone(): raise ValueError('Select a current source observation')
    return out
@app.post('/api/submissions')
def submit():
    try: p=validate_submission(request.get_json(silent=True))
    except ValueError as e: return fail(str(e))
    id=secrets.token_hex(12); token=secrets.token_urlsafe(24); t=now()
    with db() as c:
        c.execute('INSERT INTO submissions VALUES (?,?,?,?,?,?)',(id,hashlib.sha256(token.encode()).hexdigest(),json.dumps(p),t,t,1))
        c.execute('INSERT INTO revisions VALUES (?,?,?,?)',(id,1,json.dumps(p),t))
    return jsonify(id=id,edit_token=token,revision=1),201
@app.get('/api/submissions/<id>')
def get_submission(id):
    with db() as c: r=c.execute('SELECT * FROM submissions WHERE id=?',(id,)).fetchone()
    if not r or not hmac.compare_digest(r['token_hash'],hashlib.sha256(request.headers.get('X-Edit-Token','').encode()).hexdigest()): return fail('Record or edit token not found',404)
    return jsonify(id=id,**json.loads(r['payload']),revision=r['revision'],created=r['created'],updated=r['updated'])
@app.put('/api/submissions/<id>')
def update(id):
    try: p=validate_submission(request.get_json(silent=True))
    except ValueError as e: return fail(str(e))
    with db() as c:
        c.execute('BEGIN IMMEDIATE'); r=c.execute('SELECT * FROM submissions WHERE id=?',(id,)).fetchone()
        if not r or not hmac.compare_digest(r['token_hash'],hashlib.sha256(request.headers.get('X-Edit-Token','').encode()).hexdigest()): return fail('Record or edit token not found',404)
        if request.get_json().get('revision')!=r['revision']: return fail('Stale revision; reload the record first',409)
        rev=r['revision']+1; t=now()
        c.execute('UPDATE submissions SET payload=?,updated=?,revision=? WHERE id=?',(json.dumps(p),t,rev,id)); c.execute('INSERT INTO revisions VALUES (?,?,?,?)',(id,rev,json.dumps(p),t))
    return jsonify(id=id,revision=rev)
@app.get('/api/submissions/<id>/history')
def history(id):
    with db() as c:
        r=c.execute('SELECT token_hash FROM submissions WHERE id=?',(id,)).fetchone()
        if not r or not hmac.compare_digest(r[0],hashlib.sha256(request.headers.get('X-Edit-Token','').encode()).hexdigest()): return fail('Record or edit token not found',404)
        return jsonify(history=[{'revision':r['revision'],'changed':r['changed'],**json.loads(r['payload'])} for r in c.execute('SELECT * FROM revisions WHERE id=? ORDER BY revision',(id,))])
if __name__=='__main__':
    app.run(host=os.environ.get('HOST','127.0.0.1'),port=int(os.environ.get('PORT','8000')),debug=False)
