// Smoke test + screenshots of the app as it looks on a phone.
// usage: (from repo root) node tools/screens.js [outdir]
// Serves the repo on localhost:8790, opens the app at 400x850, waits for sync,
// screenshots the main screens and one lesson, moves a lesson into a folder,
// reloads with a 5 MB localStorage limit (like iPhone Safari) and checks it stayed.
const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..'),OUT=process.argv[2]||'screens',PORT=8790;
fs.mkdirSync(OUT,{recursive:true});
const type=f=>f.endsWith('.html')?'text/html; charset=utf-8':f.endsWith('.json')?'application/json':f.endsWith('.js')?'text/javascript':f.endsWith('.png')?'image/png':f.endsWith('.jpg')?'image/jpeg':'application/octet-stream';
const srv=http.createServer((q,r)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith(path.sep))f+='index.html';
  fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}
    if(f.endsWith('index.html'))b=Buffer.from(b.toString()
      .replace("location.protocol!=='https:'||","")            // allow auto-sync on http://localhost
      .replace("})();\n</script>","window.__S=()=>S;window.__save=()=>save();window.__render=()=>render();})();\n</script>")); // test hooks
    r.writeHead(200,{'content-type':type(f)});r.end(b)})}).listen(PORT);
const ok=(c,m)=>{console.log((c?'OK   ':'FAIL ')+m);if(!c)process.exitCode=1};
(async()=>{const b=await chromium.launch();
  const ctx=await b.newContext({viewport:{width:400,height:850},serviceWorkers:'block'});
  await ctx.addInitScript(()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(String(v).length>2400000)throw new DOMException('quota','QuotaExceededError');return o.call(this,k,v)}});
  const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/fonts.g*/**',r=>r.abort());
  await p.goto(`http://localhost:${PORT}/`);await p.waitForTimeout(8000);
  const n=await p.evaluate(()=>__S().courses.filter(c=>c.single).length);
  const packs=JSON.parse(fs.readFileSync(path.join(ROOT,'courses/index.json'))).packs.length;
  ok(n>=packs,`sync: ${n} lessons in the app, ${packs} packs in index.json`);
  await p.screenshot({path:`${OUT}/01-main.png`,fullPage:true});
  for(const [t,name] of [['review','02-review'],['cards','03-cards'],['notes','04-notes'],['stats','05-stats']]){
    const tab=p.locator(`#tabs [data-v="${t}"]`);if(await tab.count()){await tab.first().dispatchEvent('click');await p.waitForTimeout(400);await p.screenshot({path:`${OUT}/${name}.png`,fullPage:true})}}
  await p.evaluate(()=>{const t=document.querySelector('#tabs [data-v="courses"]');t&&t.click()});await p.waitForTimeout(400);
  // open first lesson and screenshot its first parts
  const row=p.locator('.item[data-key^="c:"] .row-main').first();
  if(await row.count()){await row.dispatchEvent('click');await p.waitForTimeout(800);
    for(let k=1;k<=3;k++){await p.screenshot({path:`${OUT}/10-lesson-part${k}.png`});await p.keyboard.press('ArrowRight');await p.waitForTimeout(300)}
    await p.keyboard.press('Escape');await p.goto(`http://localhost:${PORT}/`);await p.waitForTimeout(5000)}
  // move a lesson into a folder through the menu, reload, check it stayed
  await p.evaluate(()=>{__S().folders.push({id:'TEST',name:'Тест папка',space:'courses',parent:null,ord:0});__save();__render()});
  const it=p.locator('.item[data-key^="c:"]').first();const key=await it.getAttribute('data-key');
  await it.locator('.more').dispatchEvent('click');await p.waitForTimeout(300);
  await p.locator('.pop [data-act="mvsheet"]').dispatchEvent('click');await p.waitForTimeout(300);
  await p.locator('.sheet [data-act="mvto"]').filter({hasText:'Тест папка'}).dispatchEvent('click');await p.waitForTimeout(400);
  await p.reload();await p.waitForTimeout(6000);
  const f=await p.evaluate(k=>{const c=__S().courses.find(c=>'c:'+c.id===k);return c?c.folder:'NOT FOUND'},key);
  ok(f==='TEST',`folder move survives reload (got ${f})`);
  const ls=await p.evaluate(()=>(localStorage.getItem('besminut.v1')||'').length);
  ok(ls<1000000,`localStorage size ${ls} chars (lesson parts must live in IndexedDB)`);
  // multi-select: long press -> select mode, tap, move, delete with confirmation
  {
    const rows=p.locator('#app .item[data-key^="c:"]');const total=await rows.count();
    const lp=async loc=>{const bb=await loc.boundingBox();await p.mouse.move(bb.x+40,bb.y+bb.height/2);await p.mouse.down();await p.waitForTimeout(700);await p.mouse.up();await p.waitForTimeout(300)};
    await lp(rows.nth(0));
    ok(await p.locator('body.selmode').count()===1,'long press enters selection mode');
    ok((await p.locator('#selbar').innerText()).includes('1'),'counter shows 1');
    await p.screenshot({path:`${OUT}/20-select-1.png`});
    const bb=await rows.nth(1).boundingBox();await p.mouse.click(bb.x+40,bb.y+bb.height/2);await p.waitForTimeout(200);
    ok((await p.locator('#selbar').innerText()).includes('2'),'tap adds to selection (counter 2)');
    ok(await p.locator('#ov:visible,#overlay:visible').count()===0,'tap in selection mode does not open a lesson');
    await p.locator('#selact [data-act="selall"]').click();await p.waitForTimeout(200);
    const all=await p.locator('#app .item.picked').count();ok(all>=total,`select all picks every row (${all}/${total}+)`);
    await p.screenshot({path:`${OUT}/21-select-all.png`,fullPage:false});
    // back to 2 picked, move into folder
    await p.locator('#selact [data-act="selcancel"]').click();ok(await p.locator('body.selmode').count()===0,'cancel leaves selection mode');
    await lp(rows.nth(0));const b2=await rows.nth(1).boundingBox();await p.mouse.click(b2.x+40,b2.y+b2.height/2);await p.waitForTimeout(200);
    const keys=await p.evaluate(()=>[...document.querySelectorAll('#app .item.picked')].map(r=>r.dataset.key));
    await p.locator('#selact [data-act="selmv"]').click();await p.waitForTimeout(300);await p.screenshot({path:`${OUT}/22-select-move.png`});
    await p.locator('.sheet [data-act="mvto"]').filter({hasText:'Тест папка'}).click();await p.waitForTimeout(400);
    const moved=await p.evaluate(ks=>ks.every(k=>{const c=__S().courses.find(c=>'c:'+c.id===k);return c&&c.folder==='TEST'}),keys);
    ok(moved&&keys.length===2,'bulk move puts both lessons into the folder');ok(await p.locator('body.selmode').count()===0,'selection mode ends after move');
    // delete: confirmation shows count, cancel keeps data, confirm removes
    const before=await p.evaluate(()=>__S().courses.length);
    await lp(rows.nth(0));await p.locator('#selact [data-act="selrm"]').click();await p.waitForTimeout(300);
    const txt=await p.locator('.sheet').innerText();ok(/1/.test(txt),'delete confirmation mentions the count');await p.screenshot({path:`${OUT}/23-select-delete-confirm.png`});
    await p.locator('.sheet [data-act="sclose"]').filter({hasText:'Бас тарту'}).click();await p.waitForTimeout(200);
    ok(await p.evaluate(()=>__S().courses.length)===before,'cancelled confirmation deletes nothing');
    await p.locator('#selact [data-act="selrm"]').click();await p.waitForTimeout(200);await p.locator('.sheet [data-act="selrmgo"]').click();await p.waitForTimeout(400);
    ok(await p.evaluate(()=>__S().courses.length)===before-1,'confirmed delete removes exactly the selected item');
    await p.screenshot({path:`${OUT}/24-after-delete.png`});
  }
  ok(!errs.length,'no page errors'+(errs.length?': '+errs.join(' | '):''));
  console.log(`screenshots in ${OUT}/`);await b.close();srv.close()})();
