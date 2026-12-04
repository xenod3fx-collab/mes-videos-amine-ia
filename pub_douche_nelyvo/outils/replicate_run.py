# Utilitaire Replicate (urllib + UA générique, auth injectée par le proxy) : create / poll / download
import json, time, sys, base64, urllib.request, urllib.error
UA={'User-Agent':'curl/8.5.0','Content-Type':'application/json'}
def req(method,url,body=None):
    r=urllib.request.Request(url,data=(json.dumps(body).encode() if body is not None else None),headers=UA,method=method)
    try:
        with urllib.request.urlopen(r,timeout=120) as f: return json.load(f)
    except urllib.error.HTTPError as e:
        return {'http_error':e.code,'body':e.read().decode()[:600]}
def data_uri(path,mime):
    return f'data:{mime};base64,'+base64.b64encode(open(path,'rb').read()).decode()
def create(model,inputs):
    m=req('GET',f'https://api.replicate.com/v1/models/{model}')
    ver=m['latest_version']['id']
    return req('POST','https://api.replicate.com/v1/predictions',{'version':ver,'input':inputs})
def wait(pid,every=8,limit=1500):
    t=time.time()
    while time.time()-t<limit:
        p=req('GET',f'https://api.replicate.com/v1/predictions/{pid}')
        if p.get('status') in ('succeeded','failed','canceled'): return p
        time.sleep(every)
    return p
def download(url,dest):
    r=urllib.request.Request(url,headers={'User-Agent':'curl/8.5.0'})
    with urllib.request.urlopen(r,timeout=300) as f, open(dest,'wb') as o: o.write(f.read())
