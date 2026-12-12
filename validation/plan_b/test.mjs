// SPDX-License-Identifier: GPL-3.0-only
import test from 'node:test';import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';import {execFileSync,spawnSync} from 'node:child_process';
import {createServer,openai,format} from './server.mjs';
const fixture=JSON.parse(readFileSync(new URL('./typed_fixture.json',import.meta.url)));
const cli=new URL('./build/protocol_cli',import.meta.url).pathname;
const run=(op,s)=>execFileSync(cli,[op,s],{encoding:'utf8'}).trim();
async function withServer(options,fn){let server=createServer(options);await new Promise(r=>server.listen(0,'127.0.0.1',r));try{await fn('http://127.0.0.1:'+server.address().port);}finally{server.closeAllConnections();await new Promise(r=>server.close(r));}}
test('TI tokenizer payload -> actual C++ firmware decoder -> HTTP -> same C++ page/token encoder',async()=>{
 const [question,path]=run('decode',fixture.payloadHex).split('\n');assert.equal(question,fixture.question);
 await withServer({},async base=>{const r=await fetch(base+path);assert.equal(r.status,200);assert.ok(r.headers.get('content-type').startsWith('text/plain'));
 const answer=await r.text();assert.match(answer,/MOCK ONLY/);const pages=run('answer',answer).split('\n');assert.ok(pages.length>1);
 for(const hex of pages){const raw=Buffer.from(hex,'hex');assert.ok(raw.readUInt16LE(0)<=96);assert.equal(raw.length-2,raw.readUInt16LE(0));}
 });
});
test('invalid input tokens, malformed length, lower case rejected, 240 limit',()=>{
 for(const hex of ['0100bb','020041','0000','0100ff','0100b0bb'])assert.notEqual(spawnSync(cli,['decode',hex]).status,0);
 assert.notEqual(spawnSync(cli,['answer','<html>error</html>']).status,0);
 assert.notEqual(spawnSync(cli,['answer','A'.repeat(1537)]).status,0);
});
test('backend validation duplicate/empty/oversized questions',async()=>{await withServer({},async base=>{
 for(const q of ['','?question=','?question=A&question=B','?question='+ 'A'.repeat(241),'?question=lowercase'])assert.equal((await fetch(base+'/gpt/ask'+q)).status,400);
});});
test('provider request payload (mock fetch, no credentials used)',async()=>{
 let seen;const result=await openai(fixture.question,{key:'FAKE',model:'test-model',fetcher:async(url,opts)=>{seen=JSON.parse(opts.body);assert.equal(url,'https://api.openai.com/v1/chat/completions');return {ok:true,json:async()=>({choices:[{message:{content:'X=1 OR X=-3'}}]})};}});
 assert.equal(result,'X=1 OR X=-3');assert.equal(seen.messages[1].content,fixture.question);
});
test('offline, timeout and malformed provider response -> bounded 502',async()=>{
 for(const ask of [async()=>{throw Error('offline')},()=>new Promise(()=>{}),async()=>undefined,async()=>({wrong:true}),async()=>'<html>ERROR</html>'])await withServer({mode:'live',ask,timeout:20},async base=>{let r=await fetch(base+'/gpt/ask?question=X');assert.equal(r.status,502);assert.equal(await r.text(),'PROVIDER ERROR OR TIMEOUT');});
});
test('bad upstream JSON and API status rejected, formatting stays safe',async()=>{
 await assert.rejects(openai('X',{key:'FAKE',model:'test',fetcher:async()=>({ok:false})}));
 await assert.rejects(openai('X',{key:'FAKE',model:'test',fetcher:async()=>({ok:true,json:async()=>{throw Error('bad json')}})}));
 assert.equal(format('x = 1\nStep 2'),'X = 1 STEP 2');
});
