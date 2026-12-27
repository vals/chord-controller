// node shoot.js <shots.json> <outdir>   Renders every shot in the JSON with scene.html.
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const shots=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);s.end();return}
 s.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.stl')?'application/octet-stream':'text/html'});s.end(d)})}).listen(8766,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const sh of shots){const p=await b.newPage({viewport:{width:1500,height:sh.h||950},deviceScaleFactor:1.5});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('http://localhost:8766/scene.html?c='+encodeURIComponent(JSON.stringify(sh)));await p.waitForFunction('document.title==="done"',{timeout:90000}).catch(e=>console.log('timeout',sh.name));
  await p.waitForTimeout(400);await p.screenshot({path:path.join(out,sh.name+'.raw.png')});await p.close();console.log(sh.name)}
 await b.close();srv.close()});
