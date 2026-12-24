"""End-to-end API acceptance tests using only Python's stdlib."""
import base64, json, os, pathlib, shutil, socket, subprocess, tempfile, time, urllib.request, urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1]
PROJECT=ROOT.name
with tempfile.TemporaryDirectory() as tmp:
    sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
    env=dict(os.environ,PORT=str(port),BIND_HOST='127.0.0.1',DATA_PATH=str(pathlib.Path(tmp)/'state.sqlite3'),GEMINI_API_KEY='',DATABASE_URL='',ADMIN_USER='admin',ADMIN_PASSWORD='demo-admin-2026',VIEWER_USER='viewer',VIEWER_PASSWORD='demo-viewer-2026')
    base=f'http://127.0.0.1:{port}'
    proc=None
    def start():
        global proc
        proc=subprocess.Popen([__import__('sys').executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(port)],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        for _ in range(100):
            if proc.poll() is not None: raise RuntimeError(proc.stdout.read())
            try:
                if request('/api/health')['status']=='UP':return
            except (OSError,urllib.error.URLError):pass
            time.sleep(.1)
        raise RuntimeError('Server did not start')
    def stop():
        if proc and proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=6)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    def request(path,body=None,token='',status=200,raw=False):
        headers={'Authorization':'Bearer '+token} if token else {}
        payload=None if body is None else json.dumps(body).encode()
        if payload is not None:headers['Content-Type']='application/json'
        req=urllib.request.Request(base+path,data=payload,headers=headers)
        try:res=urllib.request.urlopen(req,timeout=15)
        except urllib.error.HTTPError as e:res=e
        with res: actual=res.code; result=res.read().decode()
        assert actual==status, (path,actual,status,result)
        return result if raw else json.loads(result)
    def login(name,password):return request('/api/login',{'username':name,'password':password})['token']
    def wait_run(token,id,status):
        for _ in range(80):
            run=next(r for r in request('/api/state',token=token)['data']['runs'] if r['id']==id)
            if run['status']==status:return run
            time.sleep(.1)
        raise AssertionError(run)
    try:
        start()
        assert request('/api/health')['aiMode']=='demo'
        assert '<div id="root">' in request('/',raw=True)
        request('/api/state',status=401)
        request('/api/login',{'username':'admin','password':'wrong'},status=401)
        admin=login('admin','demo-admin-2026');viewer=login('viewer','demo-viewer-2026')
        assert request('/api/session',token=viewer)['role']=='viewer'
        initial=request('/api/state',token=admin)['data']
        if 'workflow' in PROJECT:
            request('/api/runs',{},viewer,status=403)
            w=request('/api/workflows',{'name':'Test workflow','description':'Test review and publish','steps':[{'name':'Classify','type':'CLASSIFY','prompt':'Classify ticket'},{'name':'Review','type':'APPROVAL','prompt':'Approve response'},{'name':'Finish','type':'OUTPUT','prompt':'Record result'}]},admin)
            r=request('/api/runs',{'workflowId':w['id'],'input':'Urgent refund request'},admin)
            run=wait_run(admin,r['id'],'WAITING_APPROVAL')
            assert 'Billing' in run['results'][0]['output'] and 'High' in run['results'][0]['output']
            request('/api/runs/approve',{'id':r['id'],'note':'Reviewed'},viewer,status=403)
            request('/api/runs/approve',{'id':r['id'],'note':'Reviewed'},admin)
            run=wait_run(admin,r['id'],'COMPLETED')
            assert len(run['results'])==3 and 'Billing' in run['results'][-1]['output']
            request('/api/runs/approve',{'id':r['id'],'note':'Again'},admin,status=409)
            r2=request('/api/runs',{'workflowId':w['id'],'input':'Second test'},admin)
            wait_run(admin,r2['id'],'WAITING_APPROVAL')
            request('/api/runs/reject',{'id':r2['id'],'note':'Needs rework'},admin)
            wait_run(admin,r2['id'],'REJECTED')
            bucket='runs';record=r['id']
        elif 'knowledge' in PROJECT:
            request('/api/documents',{},viewer,status=403)
            d=request('/api/documents',{'title':'Test lighthouse','content':'The lighthouse access code is orange. Maintenance inspections occur every Monday at noon.'},admin)
            a=request('/api/ask',{'question':'What is the lighthouse access code?'},admin)
            assert a['sources'][0]['documentId']==d['id'] and 'orange' in a['answer']
            ev=request('/api/evaluate',{'query':'lighthouse access code','documentId':d['id']},admin)
            assert ev['rank']==1 and ev['hitAt5'] and ev['reciprocalRank']==1
            a=request('/api/ask',{'question':'quasar xyzzy nonexistent'},admin)
            assert not a['sources'] and 'No relevant evidence' in a['answer']
            upload=request('/api/documents',{'title':'Upload test','filename':'test.txt','base64':base64.b64encode(b'The zebra crossing is near the station entrance.').decode()},admin)
            assert upload['chunks']>=1
            request('/api/documents/delete',{'id':upload['id']},admin)
            assert not any(x['documentId']==upload['id'] for x in request('/api/state',token=admin)['data']['chunks'])
            bucket='documents';record=d['id']
        else:
            request('/api/logs',{},viewer,status=403)
            service='smoke-test-service'
            for i in range(4):
                request('/api/logs',{'service':service,'level':'ERROR','message':'Upstream connection timeout','latency':1000,'traceId':'test-'+str(i)},admin)
            found=[i for i in request('/api/state',token=admin)['data']['incidents'] if i['service']==service]
            assert len(found)==1 and found[0]['errorCount']==4
            inc=found[0]
            a=request('/api/incidents/analyze',{'id':inc['id']},admin);assert 'Demo diagnosis' in a['analysis']
            request('/api/incidents/approval',{'id':inc['id'],'decision':'REQUESTED','note':'Review possible mitigation'},admin)
            request('/api/incidents/approval',{'id':inc['id'],'decision':'APPROVED','note':'Approved for planning'},admin)
            request('/api/incidents/update',{'id':inc['id'],'status':'RESOLVED'},admin)
            metrics=request('/metrics',raw=True);assert 'portfolio_open_incidents' in metrics and service in metrics
            bucket='incidents';record=inc['id']
        stop();start();admin=login('admin','demo-admin-2026')
        assert any(r['id']==record for r in request('/api/state',token=admin)['data'][bucket])
        request('/api/logout',{},admin);request('/api/state',token=admin,status=401)
        print('PASS: frontend served; authentication; RBAC; domain workflow; persistence restart; logout.')
    finally:stop()
