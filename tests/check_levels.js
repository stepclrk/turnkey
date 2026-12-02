// Generates all 60 levels and checks each one: the exit needs exactly the intended doors,
// every open tile is reachable, and nothing is placed in a wall, on a door or on top of something else.
// Usage: node tests/check_levels.js [path/to/index.html]
const fs=require('fs'),path=require('path');
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','index.html'),'utf8');
const src=html.split('/*LOGIC-START*/')[1].split('/*LOGIC-END*/')[0];
const {genLevel,levelCfg,COLS,NLEVELS,DX,DY}=new Function(src+';return {genLevel,levelCfg,COLS,NLEVELS,DX,DY};')();
let problems=[];const rowsOut=[];
for(let i=0;i<NLEVELS;i++){
  const cfg=levelCfg(i),L=genLevel(cfg),ROWS=L.rows;
  const INF=1e9,cost=new Array(COLS*ROWS).fill(INF);
  const dq=[[7,1]];cost[COLS+7]=0;
  while(dq.length){const [x,y]=dq.shift();const c=cost[y*COLS+x];
    for(let d=0;d<4;d++){const ax=x+DX[d],ay=y+DY[d];
      if(ay<0||ay>ROWS-1||ax<0||ax>=COLS||!L.g[ay][ax])continue;
      const w=L.doors.has(ay*COLS+ax)?1:0;
      if(cost[ay*COLS+ax]>c+w){cost[ay*COLS+ax]=c+w;if(w)dq.push([ax,ay]);else dq.unshift([ax,ay]);}}}
  const need=cost[(ROWS-1)*COLS+L.exitX];
  if(need!==L.nReq+1||L.nReq!==cfg.req)problems.push([i,'doors on route',need,L.nReq,cfg.req]);
  let open=0,reach=0;for(let y=0;y<ROWS;y++)for(let x=0;x<COLS;x++)if(L.g[y][x]){open++;if(cost[y*COLS+x]<INF)reach++;}
  if(open!==reach)problems.push([i,'unreachable tiles']);
  const seen=new Set();
  const chk=(o,what)=>{const k=o.y*COLS+o.x;if(!L.g[o.y][o.x])problems.push([i,what,'in wall']);if(L.doors.has(k))problems.push([i,what,'on door']);if(seen.has(k))problems.push([i,what,'overlap']);seen.add(k);};
  seen.add(COLS+7);
  for(const s of L.sparks)chk(s,'spark');
  for(const s of L.shrines.values())chk(s,'shrine');
  for(const s of L.portals.values())chk(s,'portal');
  for(const s of L.powers.values())chk(s,'power');
  const openN=(x,y)=>{let n=0;for(let d=0;d<4;d++){const ax=x+DX[d],ay=y+DY[d];if(ay>=0&&ay<ROWS&&L.g[ay]&&L.g[ay][ax])n++;}return n;};
  for(const s of [...L.shrines.values(),...L.portals.values()])if(openN(s.x,s.y)!==1)problems.push([i,'shrine/portal not in dead end']);
  for(const s of L.spikes.values()){if(!L.g[s.y][s.x]||L.doors.has(s.y*COLS+s.x)||seen.has(s.y*COLS+s.x))problems.push([i,'spike placement']);}
  for(const s of L.spawns)if(!L.g[s.y][s.x])problems.push([i,'spawn in wall']);
  if(L.spawns.length!==cfg.ghosts.length)problems.push([i,'ghost count']);
  if(L.shrines.size!==cfg.shrines)problems.push([i,'shrines short',L.shrines.size,cfg.shrines]);
  if(L.portals.size>cfg.portals*2||(cfg.portals&&L.portals.size<2))problems.push([i,'portals',L.portals.size]);
  if(L.powers.size!==cfg.powers.length)problems.push([i,'powers short']);
  if(L.spikes.size!==cfg.spikes)problems.push([i,'spikes short']);
  rowsOut.push(`${i}: rows ${ROWS} doors ${L.doors.size} sparks ${L.sparks.length} shr ${L.shrines.size} por ${L.portals.size/2} spk ${L.spikes.size} gh ${cfg.ghosts}`);
}
console.log(rowsOut.filter((_,i)=>i%7===0).join('\n'));
console.log('problems',problems.length,JSON.stringify(problems.slice(0,30)));
process.exit(problems.length?1:0);
