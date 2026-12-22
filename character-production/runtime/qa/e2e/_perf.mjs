import { chromium } from 'playwright-core';
const browser = await chromium.launch({ executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless:true, args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--mute-audio'] });
const page = await browser.newPage({ viewport:{width:1440,height:960} });
const logs=[]; page.on('console',m=>{ if(m.type()==='error') logs.push(m.text()); }); page.on('pageerror',e=>logs.push('PE:'+e.message));
await page.goto('http://127.0.0.1:8791/',{waitUntil:'domcontentloaded'});
await page.waitForFunction(()=>window.__studio && window.__studio.ready,null,{timeout:120000});
await page.evaluate(()=>{ window.__ticks=0; const loop=()=>{ window.__ticks++; requestAnimationFrame(loop); }; requestAnimationFrame(loop); });
for(let i=0;i<4;i++){ await new Promise(r=>setTimeout(r,1500)); const x=await page.evaluate(()=>({ticks:window.__ticks, fps:window.__studio.state.fps, mix:window.__studio.characters.jay.mixer.time, info:window.__studio.renderer.info.render, webdriver:navigator.webdriver})); console.log(i,x); }
console.log('logs',logs);
await browser.close();
