import os,json,time,urllib.request,urllib.error,sys
B='https://api.sign-speak.com/v1'
def req(m,p,body=None,raw=False):
    r=urllib.request.Request(B+p,method=m,data=json.dumps(body).encode() if body else None,
        headers={'Authorization':'Bearer '+os.environ['SSK'],'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r,timeout=300) as x:
            d=x.read(); return x.status,(d if raw else json.loads(d))
    except urllib.error.HTTPError as e:
        print(m,p,e.code,e.read().decode()[:800]); raise SystemExit(1)
def poll(p):
    for i in range(120):
        s,d=req('GET',p); st=d.get('status'); print(p,st,flush=True)
        if st in ('completed','failed','canceled'): return d
        time.sleep(5)
    raise SystemExit('timeout '+p)
SEG=[
 {"text":"Attention, this is a flood warning for the river district. Please listen carefully.","start":0,"end":9},
 {"text":"Move to higher ground now. Do not drive through water on the road.","start":11,"end":20},
 {"text":"Shelters are open at the community hall and the high school. Bring medicine and identification.","start":22,"end":32}]
if __name__=='__main__':
    a=sys.argv[1]
    if a=='gen':
        s,d=req('POST','/sign/generations',{"model":"slg.3.md","avatar":"v2-subject-1","input":{"segments":SEG}})
        print(s,d.get('id'),d.get('status')); d=poll('/sign/generations/'+d['id'])
        json.dump(d,open('/tmp/iris/gen.json','w'),indent=1); print(json.dumps(d)[:2000])
    elif a=='tts':
        s,d=req('POST','/audio/speech',{"model":"tts.1","segments":SEG,"voice":"default-female"},raw=True)
        open('/tmp/iris/speech.bin','wb').write(d); print(s,len(d),d[:12])
