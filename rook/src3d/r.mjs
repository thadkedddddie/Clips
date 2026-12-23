import {chromium} from 'playwright-core';import {spawn} from 'child_process';import fs from 'fs';
const [ep,mode,...a]=process.argv.slice(2);
const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto('file://'+process.cwd()+'/'+ep+'/i.html');await p.waitForFunction('window.ready',{timeout:60000});
const get=async i=>Buffer.from((await p.evaluate(i=>frame(i),i)).split(',')[1],'base64');
if(mode=='still'){const t0=Date.now();const d=ep+'/s';fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d);let ts=a.length?a.map(Number):(await p.evaluate(()=>shotTimes)).map(([s,e])=>s+(e-s)*.7);for(const t of ts)fs.writeFileSync(`${d}/${t.toFixed(2).padStart(6,'0')}.jpg`,await get(Math.round(t*30)));console.log(ts.length,(Date.now()-t0)/ts.length,'ms/frame')}
else{const [s,e,out]=[+a[0],+a[1],a[2]];const tmp=out.replace('.mp4','_t.mp4');const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30',tmp]);for(let i=s;i<e;i++){const d=await get(i);if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();const code=await new Promise(r=>f.on('close',r));if(code==0)fs.renameSync(tmp,out);console.log(out,code)}
await b.close();
