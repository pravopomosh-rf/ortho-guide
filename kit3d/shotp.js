const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const R='/home/claude/st/web';const L=process.argv[2],ts=process.argv[3].split(',').map(Number),out=process.argv[4];
const srv=http.createServer((q,s)=>{const p=path.join(R,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(p)||fs.statSync(p).isDirectory()){s.writeHead(404);return s.end();}s.writeHead(200,{'Content-Type':{'.js':'text/javascript','.html':'text/html','.woff2':'font/woff2'}[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(s);}).listen(0);
(async()=>{const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await br.newPage({viewport:{width:1080,height:1920}});pg.on('pageerror',e=>console.log('ERR',e.message));pg.on('console',m=>{if(m.type()=='error')console.log('CON',m.text())});
await pg.goto('http://localhost:'+srv.address().port+'/'+(process.env.PAGE||'index.html')+'?lang='+L);await pg.waitForFunction('window.READY===true',{timeout:90000});
for(const t of ts){await pg.evaluate(t=>window.render(t),t-0.5);const t0=Date.now();await pg.evaluate(t=>window.render(t),t);await pg.screenshot({path:`${out}_${t}.jpg`,type:'jpeg',quality:85});console.log(t,Date.now()-t0,'ms');}
await br.close();srv.close();})();
