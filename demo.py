"""Offline sample dashboard. No external data or saved reports."""
import os
import tempfile
import time
import secrets

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        os.environ.update(DATA_DIR=folder, LOCAL_HTTP='1', BULB_AUTH_KEY=secrets.token_urlsafe(32))
        from app import app, db, snapshot
        from flask import session
        @app.before_request
        def simulate():
            from flask import request
            if request.path != '/api/state':
                return
            now=int(time.time())
            with db(True) as c:
                for i,label in enumerate(['atlas','nimbus','cinder','orion']):
                    host=label+'-demo.firebaseio.com'
                    c.execute('INSERT OR IGNORE INTO projects(host) VALUES (?)',(host,))
                    stamp=now-now%5
                    last=c.execute('SELECT stamp FROM projects WHERE host=?',(host,)).fetchone()[0]
                    if last and (stamp<=last or i==3):
                        continue
                    rows=[]
                    for j in range(1,10-i):
                        state='offline' if j==6 else 'retry' if (stamp//15+i+j)%8==0 else 'ok'
                        rows.append((f'Station-{j:02}',stamp-(130 if state=='offline' else j),state))
                    snapshot(c,host,stamp-95 if i==3 else stamp,'ok',rows)
        @app.get('/demo')
        def demo_login():
            from flask import redirect
            session['auth']=True
            return redirect('/')
        print('Synthetic demo only. Open http://127.0.0.1:8091/demo',flush=True)
        app.run(host='127.0.0.1', port=8091)
