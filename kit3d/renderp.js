const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const R='/home/claude/st/web';const L=process.argv[2],out=process.argv[3],FPS=+(process.env.FPS||30);
const srv=http.createServer((q,s)=>{const p=path.join(R,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(p)||fs.statSync(p).isDirectory()){s.writeHead(404);return s.end();}s.writeHead(200,{'Content-Type':{'.js':'text/javascript','.html':'text/html','.woff2':'font/woff2'}[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(s);}).listen(0);
(async()=>{const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await br.newPage({viewport:{width:1080,height:1920}});pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto('http://localhost:'+srv.address().port+'/'+(process.env.PAGE||'index.html')+'?lang='+L+(process.env.QD?'&d='+encodeURIComponent(process.env.QD):''));await pg.waitForFunction('window.READY===true',{timeout:90000});
const DUR=await pg.evaluate('window.DUR');const n=Math.round(DUR*FPS);
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-r','30','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now();
for(let i=0;i<n;i++){await pg.evaluate(t=>window.render(t),i/FPS);const b=await pg.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r));
 if(i%300==0)console.log(L,i,'/',n,((Date.now()-t0)/1000|0)+'s');}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close();srv.close();console.log('done',L,((Date.now()-t0)/1000|0)+'s');})();
