import os,sys,json,time,urllib.request,uuid
sys.path.insert(0,os.path.dirname(__file__)); from api import req,poll,B
def upload(path):
    b='----'+uuid.uuid4().hex; data=open(path,'rb').read()
    body=(f'--{b}\r\nContent-Disposition: form-data; name="purpose"\r\n\r\ninput\r\n'
          f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(path)}"\r\nContent-Type: video/mp4\r\n\r\n').encode()+data+f'\r\n--{b}--\r\n'.encode()
    r=urllib.request.Request(B+'/files',method='POST',data=body,headers={'Authorization':'Bearer '+os.environ['SSK'],'Content-Type':f'multipart/form-data; boundary={b}'})
    with urllib.request.urlopen(r,timeout=300) as x: d=json.load(x)
    print('file',d['id'],d.get('status'))
    for _ in range(60):
        s,d=req('GET','/files/'+d['id'])
        if d.get('status')=='ready': return d['id']
        time.sleep(3)
    raise SystemExit('file not ready '+json.dumps(d))
if __name__=='__main__':
    path,kind,out=sys.argv[1],sys.argv[2],sys.argv[3]; fid=upload(path)
    if kind=='sign': s,d=req('POST','/sign/translations',{"model":"iris.5.gaze","input":{"file_id":fid}}); p='/sign/translations/'
    else: s,d=req('POST','/audio/transcriptions',{"model":"asr.1","input":{"file_id":fid},"language":"en"}); p='/audio/transcriptions/'
    print(s,d['id']); d=poll(p+d['id']); json.dump(d,open(out,'w'),indent=1); print(json.dumps(d)[:3000])
