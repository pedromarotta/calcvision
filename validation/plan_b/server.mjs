// SPDX-License-Identifier: GPL-3.0-only
// Modified 2026-12-08 from ChromaLock TI-32 /gpt/ask contract. No Express required.
import http from 'node:http';
import {pathToFileURL} from 'node:url';
export function format(text) {
  if(typeof text!=='string'||!text.trim()||text.length>8192||/<\/?(?:html|script|body)\b/i.test(text))throw Error('BAD RESPONSE');
  const s=text.normalize('NFKD').toUpperCase().replace(/[^ A-Z0-9()+*/^=<>.,:\-]/g,' ').replace(/ +/g,' ').trim();
  if(!s||s.length>1536)throw Error('BAD RESPONSE');return s;
}
export async function openai(question, {fetcher=fetch, timeout=12000, key=process.env.OPENAI_API_KEY, model=process.env.PLANB_MODEL}={}) {
  if(!key||!model)throw Error('PROVIDER NOT CONFIGURED');
  const r=await fetcher('https://api.openai.com/v1/chat/completions',{
    method:'POST',signal:AbortSignal.timeout(timeout),headers:{'Content-Type':'application/json',Authorization:'Bearer '+key},
    body:JSON.stringify({model,messages:[{role:'system',content:'You are a math study tutor. Give concise worked steps under 1200 characters. Plain ASCII math only. No markdown.'},{role:'user',content:question}],max_completion_tokens:500})});
  if(!r.ok)throw Error('PROVIDER ERROR');
  const j=await r.json();return j.choices?.[0]?.message?.content;
}
export function createServer({mode='mock',ask=openai, timeout=13000}={}) {
  return http.createServer(async(req,res)=>{
    res.setHeader('Cache-Control','no-store');res.setHeader('Content-Type','text/plain; charset=us-ascii');
    const reply=(code,s)=>{res.writeHead(code,{'Content-Length':Buffer.byteLength(s)});res.end(s);};
    const u=new URL(req.url,'http://localhost');
    if(req.method!=='GET'||u.pathname!=='/gpt/ask')return reply(404,'NOT FOUND');
    const q=u.searchParams.getAll('question');
    if(q.length!==1||!q[0].trim()||q[0].length>240||!/^[ A-Z0-9()+*/^=<>.,:\-]+$/.test(q[0]))return reply(400,'BAD QUESTION');
    let timer;
    try {
      const output=mode==='mock'?'MOCK ONLY. X^2+2*X-3=0. FACTOR (X+3)*(X-1)=0. X=-3 OR X=1. CHECK BY SUBSTITUTION. '+ 'AI TUTOR MOCK NOT LIVE AI. '.repeat(5):
        await Promise.race([ask(q[0]),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('TIMEOUT')),timeout);})]);
      return reply(200,format(output));
    }catch {return reply(502,'PROVIDER ERROR OR TIMEOUT');}
    finally {clearTimeout(timer);}
  });
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const live=process.argv.includes('--live');
  if(live&&(!process.env.OPENAI_API_KEY||!process.env.PLANB_MODEL))throw Error('Set OPENAI_API_KEY and PLANB_MODEL explicitly for live mode');
  const host=process.env.PLANB_HOST||'127.0.0.1',port=Number(process.env.PLANB_PORT||8787);
  createServer({mode:live?'live':'mock'}).listen(port,host,()=>console.log('Plan B '+(live?'LIVE':'MOCK ONLY')+' listening '+host+':'+port));
}
