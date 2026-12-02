"""Plays levels through the real page with a path-finding bot, clicking Next between levels.

The bot is invulnerable (ghosts and spikes still run), so a pass proves every level can be
finished and runs without errors. It says nothing about difficulty.
Usage: python3 tests/playthrough.py [first] [last]   (0-based, last exclusive; default 0 60)
"""
import asyncio, json, sys
from playwright.async_api import async_playwright
from harness import build, launch

BOT = r"""
() => new Promise(res => {
  const T=window.__T, COLS=15, DX=[0,1,0,-1], DY=[-1,0,1,0], RACK=[2,6,8,12];
  const t0=performance.now();
  function bfs(sx,sy,pass){const R=T.L.rows,prev=new Map();const q=[[sx,sy]];prev.set(sy*COLS+sx,-1);
    for(let h=0;h<q.length;h++){const [x,y]=q[h];for(let d=0;d<4;d++){const ax=x+DX[d],ay=y+DY[d];
      if(ay<0||ay>R-1||ax<0||ax>=COLS||!T.L.g[ay][ax])continue;const k=ay*COLS+ax;if(prev.has(k)||!pass(ax,ay))continue;prev.set(k,y*COLS+x);q.push([ax,ay]);}}
    return prev;}
  function pathTo(prev,tx,ty){const out=[];let k=ty*COLS+tx;if(!prev.has(k))return null;while(k!==-1){out.push(k);k=prev.get(k);}return out.reverse();}
  function tick(){
    if(T.state==='won'||T.state==='lost'){res({ok:T.state==='won',idx:T.idx,ms:Math.round(performance.now()-t0),lives:T.lives});return;}
    if(performance.now()-t0>60000){res({ok:false,why:'timeout',idx:T.idx,P:JSON.parse(JSON.stringify(T.P))});return;}
    if(T.state==='play'){
      const P=T.P,L=T.L,R=L.rows;
      const cx=P.moving?P.tx:P.x, cy=P.moving?P.ty:P.y;
      if(cy<=R-2){
        const all=bfs(cx,cy,()=>true);const full=pathTo(all,L.exitX,R-1);
        let door=null;for(const k of full){const d=L.doors.get(k);if(d&&!d.open){door=d;break;}}
        let tx,ty;
        if(door&&P.color!==door.color){tx=RACK[door.color];ty=0;}else if(door){tx=door.x;ty=door.y;}else{tx=L.exitX;ty=R-1;}
        const pr=bfs(cx,cy,(x,y)=>{const d=L.doors.get(y*COLS+x);return !d||d.open||d.color===P.color;});
        const p=pathTo(pr,tx,ty);
        if(p&&p.length>1){const k=p[1],nx=k%COLS,ny=(k-nx)/COLS;const d=DX.findIndex((v,i)=>v===nx-cx&&DY[i]===ny-cy);if(!(P.moving&&d===P.mdir))T.steer(d);}
        else if(!p){res({ok:false,why:'no path',idx:T.idx,tx,ty,color:P.color});return;}
      }
    }
    setTimeout(tick,6);
  }
  tick();
})
"""


async def main():
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    url = build(fast=True)
    async with async_playwright() as p:
        b = await launch(p)
        errs = []
        pg = await b.new_page(viewport={"width": 390, "height": 760})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "ERR_" not in m.text else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
        await pg.goto(url)
        await pg.wait_for_timeout(400)
        if lo == 0:
            await pg.click("#bPlay")
        else:
            await pg.evaluate(f"()=>{{for(let i=0;i<{lo};i++)__T.stars[i]=2;__T.play({lo});}}")
        await pg.evaluate("()=>{__T.DEV.god=true}")
        out = []
        for i in range(lo, hi):
            r = await pg.evaluate(BOT)
            out.append(r)
            if not r.get("ok"):
                print("FAIL", json.dumps(r))
                break
            await pg.wait_for_selector("#result:not([hidden])", timeout=5000)
            if i < 59 and i < hi - 1:
                await pg.click("#bNext")
                await pg.wait_for_timeout(50)
        cleared = len([o for o in out if o.get("ok")])
        print("cleared", cleared, "of", hi - lo, "| slowest ms", max(o.get("ms", 0) for o in out))
        print("page errors", errs[:5], len(errs))
        await b.close()
        sys.exit(0 if cleared == hi - lo and not errs else 1)


asyncio.run(main())
