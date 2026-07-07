
let playerId = localStorage.getItem('dr_player_id') || null;
let selectedNode = null;
let lastState = null;
let selectedAvatar = localStorage.getItem('dr_avatar') || 'anjinho';

async function api(path, body){
  const r=await fetch(path,{method:body?'POST':'GET',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
  const j=await r.json();
  if(!r.ok) throw new Error(j.error||'Erro');
  return j;
}
function selectAvatar(id){
  selectedAvatar=id;
  localStorage.setItem('dr_avatar', id);
  document.querySelectorAll('.avatar-option').forEach(b=>b.classList.toggle('selected', b.dataset.avatar===id));
}
document.addEventListener('DOMContentLoaded', () => selectAvatar(selectedAvatar));

async function joinGame(){
  try{
    const name=document.getElementById('name').value.trim();
    const code=document.getElementById('code').value.trim();
    const res=await api('/api/join',{name,code,avatar:selectedAvatar});
    playerId=res.playerId;
    localStorage.setItem('dr_player_id',playerId);
    document.getElementById('join').classList.add('hidden');
    document.getElementById('app').classList.remove('hidden');
    render(res.state);
  }catch(e){document.getElementById('joinError').textContent=e.message;}
}

async function poll(){
  if(!playerId) return;
  try{
    const s=await api('/api/state?player_id='+playerId);
    document.getElementById('join').classList.add('hidden');
    document.getElementById('app').classList.remove('hidden');
    render(s);
  }catch(e){}
}
setInterval(poll,900);
if(playerId) poll();

function labelStatus(st){return {lobby:'Aguardando',answer:'Responder',reveal:'Resposta',complete:'Caminho final',ranking:'Ranking',finished:'Fim'}[st]||st}
function normalizeEdgeKey(a,b){return [a,b].sort().join('|')}
function getCandidateNodes(s){return new Set(s.candidateNodes||[])}
function getVisitedEdgeSet(s){
  const out=new Set();
  const preds=s.table?.predecessors||{};
  (s.table?.visited||[]).forEach(v=>{const p=preds[v]; if(p && p!=='-') out.add(normalizeEdgeKey(v,p));});
  return out;
}
function getCandidateEdgeSet(s){
  const out=new Set();
  const visited=new Set(s.table?.visited||[]);
  const nodes=s.map?.nodes||{};
  if(!visited.size) return out;
  (s.map?.edges||[]).forEach(e=>{
    const a=e[0], b=e[1];
    const aVisited=visited.has(a), bVisited=visited.has(b);
    if(aVisited !== bVisited && nodes[a] && nodes[b]) out.add(normalizeEdgeKey(a,b));
  });
  return out;
}
function getRevealEdgeKey(s){
  const p=s.table?.predecessors?.[s.expected];
  return p && p!=='-' ? normalizeEdgeKey(p, s.expected) : null;
}
function getEdgeVisual(s,a,b,finalMode=false){
  const key=normalizeEdgeKey(a,b);
  if(finalMode && edgeInPath(a,b,s.map.solution||[])) return {line:'edge final', weight:'final'};
  if(s.status==='reveal' && key===getRevealEdgeKey(s)) return {line:'edge reveal', weight:'reveal'};
  if(getVisitedEdgeSet(s).has(key)) return {line:'edge visited', weight:'visited'};
  if(getCandidateEdgeSet(s).has(key)) return {line:'edge candidate', weight:'candidate'};
  return {line:'edge', weight:''};
}
function nodeClass(s,id){
  const classes=['node'];
  const processed=new Set(s.processedNodes||[]);
  const candidates=getCandidateNodes(s);
  if(processed.has(id)) classes.push('processed'); else classes.push('open');
  if(candidates.has(id)) classes.push('candidate');
  if(id===s.map.start) classes.push('start');
  if(id===s.map.target) classes.push('target');
  if(id===s.currentNode && s.status!=='lobby' && s.status!=='ranking') classes.push('current');
  if(s.status==='reveal' && id===s.expected) classes.push('correct');
  if(s.status==='complete' && id===s.map.target) classes.push('correct');
  if(id===selectedNode && s.status==='answer' && !s.playerAnswer) classes.push('selected');
  if(s.status==='answer' && !s.playerAnswer && candidates.has(id)) classes.push('clickable');
  return classes.join(' ');
}

function render(s){
  lastState=s;
  document.getElementById('roomCode').textContent=s.code;
  document.getElementById('myScore').textContent=s.player?s.player.score:0;
  document.getElementById('statusText').textContent=labelStatus(s.status);
  if(s.status==='ranking'||s.status==='finished'){renderRankingScreen(s);return}
  document.getElementById('rankingScreen').classList.add('hidden');
  document.getElementById('gameScreen').classList.remove('hidden');
  renderGame(s);
}

function renderGame(s){
  document.getElementById('mapTitle').textContent=s.map.title;
  document.getElementById('mapSub').textContent=`${s.map.subtitle}${s.map.difficulty ? ` · ${s.map.difficulty}` : ''}`;
  document.getElementById('progressBar').style.width=Math.max(0,Math.min(100,s.progressPercent||0))+'%';
  document.getElementById('phaseBadge').textContent=labelStatus(s.status);

  const confirmed=!!s.playerAnswer;
  if(s.status==='lobby'){
    document.getElementById('instruction').textContent=`Aguarde o apresentador iniciar. Nó inicial: ${s.map.start}.`;
  } else if(s.status==='answer' && !confirmed){
    document.getElementById('instruction').textContent=`Escolha o próximo vértice com menor distância. ${s.tieBreak || ''}`.trim();
  } else if(s.status==='answer' && confirmed){
    document.getElementById('instruction').textContent='Resposta registrada. Aguarde os demais jogadores.';
  } else if(s.status==='reveal'){
    document.getElementById('instruction').textContent=`Resposta da rodada: ${s.expected}. Aguarde a próxima etapa.`;
  } else if(s.status==='complete'){
    document.getElementById('instruction').textContent=`Destino alcançado. Caminho final: ${(s.map.solution||[]).join(' → ')}.`;
  }

  const box=document.getElementById('selectedBox');
  if(confirmed){
    const bonus=s.playerAnswer.speedBonus?` · bônus +${s.playerAnswer.speedBonus}`:'';
    box.className=s.playerAnswer.correct?'notice ok':'notice bad';
    box.textContent=`Sua resposta foi registrada: ${s.playerAnswer.node}${bonus}`;
  } else if(selectedNode && s.status==='answer'){
    box.className='notice';
    box.textContent=`Selecionado: ${selectedNode}. Confirme para salvar.`;
  } else {
    box.className='notice hidden';
  }
  document.getElementById('confirmBtn').disabled=!(s.status==='answer' && selectedNode && !confirmed);

  renderGraph(s, s.status==='complete');
  renderDijkstraTable(s);
  renderMiniRanking(s.ranking);
}

function renderGraph(s, finalMode){
  const svg=document.getElementById('graph');
  svg.innerHTML='';
  const map=s.map;
  for(const e of map.edges){
    const [a,b,w]=e;
    const na=map.nodes[a], nb=map.nodes[b], offset=e[3]||{};
    const meta=getEdgeVisual(s,a,b,finalMode);
    line(svg,na.x,na.y,nb.x,nb.y,meta.line);
    const pt=edgeWeightPoint(na,nb,offset);
    weight(svg,pt.x,pt.y,w,meta.weight);
  }
  for(const [id,n] of Object.entries(map.nodes)){
    node(svg,id,n,nodeClass(s,id), s.status==='answer' && !s.playerAnswer && getCandidateNodes(s).has(id));
  }
}

function edgeWeightPoint(na, nb, offset){
  return {x:(na.x+nb.x)/2 + (offset.dx||0), y:(na.y+nb.y)/2 + (offset.dy||0)};
}
function tx(x){return x*10}
function ty(y){return y*6.2}
function line(svg,x1,y1,x2,y2,cls){const l=document.createElementNS('http://www.w3.org/2000/svg','line'); l.setAttribute('x1',tx(x1));l.setAttribute('y1',ty(y1));l.setAttribute('x2',tx(x2));l.setAttribute('y2',ty(y2));l.setAttribute('class',cls);svg.appendChild(l)}
function weight(svg,x,y,w,kind=''){const g=document.createElementNS('http://www.w3.org/2000/svg','g'); const c=document.createElementNS('http://www.w3.org/2000/svg','circle'); c.setAttribute('cx',tx(x));c.setAttribute('cy',ty(y));c.setAttribute('r',22);c.setAttribute('class',`weight-bg ${kind}`.trim()); const t=document.createElementNS('http://www.w3.org/2000/svg','text'); t.setAttribute('x',tx(x)); t.setAttribute('y',ty(y)+6); t.setAttribute('text-anchor','middle'); t.setAttribute('class',`weight ${kind}`.trim()); t.textContent=w; g.append(c,t); svg.appendChild(g)}
function node(svg,id,n,cls,clickable){
  const g=document.createElementNS('http://www.w3.org/2000/svg','g'); g.setAttribute('class',cls);
  if(clickable) g.onclick=()=>{selectedNode=id; render(lastState)};
  const c=document.createElementNS('http://www.w3.org/2000/svg','circle'); c.setAttribute('cx',tx(n.x)); c.setAttribute('cy',ty(n.y)); c.setAttribute('r',42);
  const l=document.createElementNS('http://www.w3.org/2000/svg','text'); l.setAttribute('x',tx(n.x)); l.setAttribute('y',ty(n.y)+2); l.setAttribute('class','letter'); l.textContent=id;
  g.append(c,l);
  if(n.label){const lab=document.createElementNS('http://www.w3.org/2000/svg','text'); lab.setAttribute('x',tx(n.x)); lab.setAttribute('y',ty(n.y)+68); lab.setAttribute('class','label'); lab.textContent=n.label; g.append(lab);}
  svg.appendChild(g);
}
function edgeInPath(a,b,path){for(let i=0;i<path.length-1;i++){if((path[i]===a&&path[i+1]===b)||(path[i]===b&&path[i+1]===a)) return true;} return false;}

function renderDijkstraTable(s){
  const order=s.map.vertexOrder || Object.keys(s.map.nodes);
  const table=s.table || {distances:{}, predecessors:{}, visited:[], frontier:[]};
  const visited=new Set(table.visited||[]);
  const frontier=new Set(table.frontier||[]);
  const cellClass=(v)=>{
    const out=['table-col'];
    if(visited.has(v)) out.push('visited');
    else if(frontier.has(v)) out.push('frontier');
    if(v===s.map.start) out.push('start-col');
    if(v===s.map.target) out.push('target-col');
    if(s.status==='reveal' && v===s.expected) out.push('reveal-col');
    if(s.status==='complete' && v===s.map.target) out.push('final-col');
    return out.join(' ');
  };
  const makeRow=(title, values)=>`<tr><th>${title}</th>${order.map(v=>`<td class="${cellClass(v)}">${values[v] ?? ''}</td>`).join('')}</tr>`;
  document.getElementById('dijkstraTable').innerHTML=`
    <table class="dijkstra-table">
      <tr><th>Vértices</th>${order.map(v=>`<th class="${cellClass(v)}">${v}</th>`).join('')}</tr>
      ${makeRow('Distância', table.distances||{})}
      ${makeRow('Predecessor', table.predecessors||{})}
    </table>`;
  document.getElementById('tableHint').textContent = s.tieBreak || 'Os vértices visitados ficam destacados na tabela.';
}

async function submitAnswer(){
  if(!selectedNode || !lastState) return;
  try{
    const res=await api('/api/submit',{playerId:playerId,node:selectedNode,mapIndex:lastState.mapIndex,stepIndex:lastState.stepIndex});
    selectedNode=null;
    render(res.state);
  }catch(e){alert(e.message)}
}

function renderMiniRanking(rank){
  document.getElementById('rankingMini').innerHTML=rank.slice(0,5).map((p,i)=>`<div class="rank-row"><div class="rank-pos">${i+1}</div><div class="rank-player"><div class="avatar-stack"><img class="rank-avatar" src="${p.avatarSrc||'/static/app-icon.png'}" alt="Avatar"></div><div><b>${escapeHtml(p.name)}</b><div class="muted">${p.correct} acertos · ${p.wrong} erros · bônus ${p.speedBonus||0}</div></div></div><div class="rank-score">${p.score}</div></div>`).join('') || '<p class="muted">Nenhum jogador ainda.</p>';
}
function renderRankingScreen(s){
  document.getElementById('gameScreen').classList.add('hidden');
  const el=document.getElementById('rankingScreen');
  el.classList.remove('hidden');
  const title=s.status==='finished'?'Ranking final':'Ranking da rodada';
  el.innerHTML=`<div class="big-center"><div><h2>${title}</h2><p class="muted">${s.map.title}</p><div class="ranking">${s.ranking.map((p,i)=>`<div class="rank-row"><div class="rank-pos">${i+1}</div><div class="rank-player"><div class="avatar-stack"><img class="rank-avatar" src="${p.avatarSrc||'/static/app-icon.png'}" alt="Avatar"></div><div><b>${escapeHtml(p.name)}</b><div class="muted">${p.correct} acertos · ${p.wrong} erros · bônus ${p.speedBonus||0}</div></div></div><div class="rank-score">${p.score}</div></div>`).join('')}</div></div></div>`;
}
function escapeHtml(v){return String(v).replace(/[&<>'"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]))}
