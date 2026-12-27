const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);s.end();return}
 s.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.stl')?'application/octet-stream':'text/html'});s.end(d)})}).listen(8768,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1700,height:1250},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8768/parts.html');await p.waitForFunction('document.title==="done"',{timeout:120000}).catch(e=>console.log('timeout'));await p.waitForTimeout(500);
 await p.screenshot({path:process.argv[2]});await b.close();srv.close()});
