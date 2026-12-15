import os, tempfile, time, secrets
temp = tempfile.TemporaryDirectory()
os.environ.update(BULB_AUTH_KEY=secrets.token_hex(24),DATA_DIR=temp.name,LOCAL_HTTP='1')
from app import app, db
app.testing = True
c=app.test_client()
assert c.get('/api/state').status_code==401
assert c.post('/login',data={'key':os.environ['BULB_AUTH_KEY']}).status_code==302
assert c.get('/').status_code==200
links=['db%d.firebaseio.com'%i for i in range(1000)]
def bulk(lines):
    return c.post('/api/import',json={'links':'\n'.join(lines)},headers={'X-Bulb':'panel'})
assert bulk(links).json['added']==1000
assert bulk(links+links[:1]).status_code==400
assert bulk([links[0],'https://'+links[0]+'/',links[0]+'?auth=test','https://bad.host']).json==dict(added=0,duplicates=2,invalid=[3,4])
def token(h):
    return app.test_cli_runner().invoke(args=['enroll',h]).output.strip()
a,b=links[:2]
ka,kb=token(a),token(b)
t=int(time.time())-2
def post(h,k,rows,at=t,status='ok'):
    return c.post('/api/report/'+h,headers={'Authorization':'Bearer '+k},json=dict(at=at,health=status,devices=rows)).status_code
def get(url=''):
    return c.get('/api/state'+url).json
rows=[dict(id='node'+str(i),seen=t,state='ok') for i in range(1000)]
assert post(a,kb,rows)==401
assert post(a,ka,rows)==200
assert post(a,ka,rows)==409
assert post(b,kb,[dict(id='node0',seen=t-61,state='ok')])==200
assert post(b,kb,[rows[0],rows[0]],t+1)==400
assert post(b,kb,[dict(rows[0],body='unexpected')],t+1)==400
state=get()
assert len(state['devices'])==1001
assert sum(r['status']=='online' for r in state['devices'])==1000
assert state['more']
assert get('?before='+str(state['events'][-1]['id']))['events'][0]['id']<state['events'][-1]['id']
assert len(get('?host='+a+'&alias=node0')['events'])==1
assert post(b,kb,[],t+1,'error')==200
with db(True) as conn:
    conn.execute('UPDATE projects SET stamp=? WHERE host=?',(t-65,a))
assert all(d['status']=='unknown' for d in get()['devices'])
print('PASS: access, 1000 projects, 1001 devices, isolation, stale, failure, validation and history')
