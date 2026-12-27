const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);s.end();return}
 s.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'text/html'});s.end(d)})}).listen(8765,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1600,height:Number(process.argv[5]||1700)},deviceScaleFactor:Number(process.argv[3]||1)});
 p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8765/'+(process.argv[4]||'r3.html'));await p.waitForFunction('document.title==="done"',{timeout:60000}).catch(e=>console.log('timeout'));
 await p.waitForTimeout(500);await p.screenshot({path:process.argv[2]});await b.close();srv.close()});
