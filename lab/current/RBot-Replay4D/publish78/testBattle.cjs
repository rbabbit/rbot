let s=require('fs').readFileSync('testticker.cjs','utf8').replace('Ticker','BattleStats').replace("if(id===54)await p.screenshot({path:'ticker.png'});",`
await p.screenshot({path:'stats'+id+'.png',clip:{x:0,y:0,width:1536,height:159}});
await p.click('#techToggle');await p.locator('.logRows img').first().waitFor();await p.evaluate(()=>Promise.all([...document.querySelectorAll('img.art')].map(i=>i.decode())));
console.log(await p.locator('.art').count(),await p.locator('.feed img').count());await p.click('#closeTech');`)
eval(s.replace("await p.close()", "console.log(await p.locator(\u0027.score\u0027).allInnerTexts());await p.close()"))


