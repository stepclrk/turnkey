"""Checks the near-miss screens: a far loss, a loss one door short (second chance offered,
taken, then not offered again) and a win one spark short of three stars.
Usage: python3 tests/near_miss.py
"""
import asyncio, sys
from playwright.async_api import async_playwright
from harness import build, launch
KILL="()=>{const G=__T.ghosts[0],P=__T.P;G.x=G.tx=P.x;G.y=G.ty=P.y;G.fx=P.x;G.fy=P.y;G.t=0;G.moving=false;G.wait=0;}"
CARD="()=>({title:rTitle.textContent,text:rText.hidden?null:rText.textContent,near:rNear.hidden?null:rNear.textContent,pips:[...rProx.children].map(e=>e.className?1:0).join(''),proxHidden:rProx.hidden,second:!bSecond.hidden,next:bNext.textContent,nextPrimary:bNext.classList.contains('primary'),replay:bReplay.hidden?null:bReplay.textContent,state:__T.state,lives:__T.lives})"
async def die(pg):
    for n in range(4):
        st=await pg.evaluate("()=>__T.state")
        if st!='play': break
        await pg.evaluate(KILL); await pg.wait_for_timeout(2300)
    await pg.wait_for_selector('#result:not([hidden])',timeout=4000)
async def main():
    async with async_playwright() as p:
        b=await launch(p)
        errs=[]
        pg=await b.new_page(viewport={'width':390,'height':760})
        pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto(build()); await pg.wait_for_timeout(400)
        await pg.evaluate("()=>{__T.stars.fill(3,0,20);__T.play(14)}"); await pg.wait_for_timeout(900)
        # A: far loss
        await die(pg); a=await pg.evaluate(CARD); print('A far   ',a)
        assert a['title']=='Out of hearts' and not a['second'] and a['pips']=='000'
        # B: near loss -> second chance -> lose again
        await pg.click('#bNext'); await pg.wait_for_timeout(900)
        await pg.evaluate("()=>{for(const d of __T.L.doors.values())if(!d.exit){d.open=true;d.anim=1;}}")
        await die(pg); c=await pg.evaluate(CARD); print('B near  ',c)
        assert c['title']=='So close' and c['second'] and not c['nextPrimary'] and c['pips']=='110'
        await pg.click('#bSecond'); await pg.wait_for_timeout(300)
        v=await pg.evaluate("()=>({state:__T.state,lives:__T.lives,hidden:result.hidden,hearts:document.querySelectorAll('#hHearts svg:not(.off)').length})"); print('B revive',v)
        assert v['state']=='play' and v['lives']==1 and v['hidden']
        await pg.wait_for_timeout(2600)
        await die(pg); g=await pg.evaluate(CARD); print('B again ',g)
        assert g['title']=='So close' and not g['second'] and g['nextPrimary']
        # C: win one spark short, no hits
        await pg.click('#bNext'); await pg.wait_for_timeout(900)
        await pg.evaluate("()=>{__T.calm();const L=__T.L,P=__T.P;for(const d of L.doors.values()){d.open=true;d.anim=1;}L.sparks.forEach((s,i)=>{if(i)s.got=true;});__T.setSparks(L.sparks.length-1);P.x=P.tx=L.exitX;P.y=P.ty=L.rows-2;P.t=0;P.moving=false;__T.steer(2);}")
        await pg.wait_for_selector('#result:not([hidden])',timeout=4000)
        w=await pg.evaluate(CARD); print('C win   ',w)
        assert w['near']=='One spark short of three stars.' and w['replay']=='Replay for three stars'
        print('page errors',errs)
        await b.close()
        sys.exit(1 if errs else 0)
asyncio.run(main())
