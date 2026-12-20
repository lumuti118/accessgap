// Key stays server-side. One URL, both endpoints, poll to completion.
const B='https://api.sign-speak.com/v1';
async function call(m,p,body){
 const r=await fetch(B+p,{method:m,headers:{Authorization:'Bearer '+process.env.SIGN_SPEAK_API_KEY,'Content-Type':'application/json'},
  body:body?JSON.stringify(body):undefined});
 const d=await r.json().catch(()=>({}));
 if(!r.ok)throw new Error(d?.error?.message||('Sign-Speak '+r.status)); return d}
async function job(path,body){let d=await call('POST',path,body);
 for(let i=0;i<50&&!['completed','failed','canceled'].includes(d.status);i++){
  await new Promise(s=>setTimeout(s,4000)); d=await call('GET',path+'/'+d.id)}
 if(d.status!=='completed')throw new Error('job '+d.status); return d}
const clean=d=>({model:d.model,confidence:d.confidence,text:d.text,
 segments:(d.segments||[]).map(s=>({start:s.start,end:s.end,text:s.text}))});
export default async function handler(req,res){
 if(req.method!=='POST')return res.status(405).json({error:'POST only'});
 if(!process.env.SIGN_SPEAK_API_KEY)return res.status(503).json({error:'demo key not configured'});
 const url=String(req.body?.url||'');
 if(!/^https:\/\/[^\s]+\.(mp4|mov|webm|m4v)(\?[^\s]*)?$/i.test(url))
  return res.status(400).json({error:'direct https video link required'});
 try{
  const [signing,speech]=await Promise.all([
   job('/sign/translations',{model:'iris.5.gaze',input:{url}}),
   job('/audio/transcriptions',{model:'asr.1',input:{url},language:'en'})]);
  const dur=Math.max(signing.usage?.input_seconds||0,speech.usage?.input_seconds||0);
  res.json({duration:dur,speech:clean(speech),signing:clean(signing)})}
 catch(e){res.status(502).json({error:String(e.message||e).slice(0,300)})}}
export const config={maxDuration:300};
