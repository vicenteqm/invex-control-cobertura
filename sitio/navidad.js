'use strict';
(() => {
 const root=document.documentElement,header=document.querySelector('header');if(!header)return;
 const get=key=>{try{return localStorage.getItem(key);}catch{return null;}};
 const set=(key,value)=>{try{localStorage.setItem(key,value);}catch{}};
 const sprites={
  santa:['........RRRR....','......RRRRRRR...','.....RRRRRRRRW..','....RRRRRRRWWWW.','...WWWWWWWWW.W..','...WWWWWWWWW....','...WFFKFFKFW....','...WFFFFFFFW....','...WWFFRRWW.....','....WWWWWW......','.....WWWW.......','....RRWWRR......','...RRRWWRRR.....','...RRRKKRRR.....','....KK..KK......','...KKK..KKK.....'],
  tree:['.......W........','......WWW.......','.......R........','......WWW.......','.....WWRWW......','....WWWWWWW.....','.....WWWWW......','....WRWWWWW.....','...WWWWWWRWW....','....WWWWWWW.....','...WWRWWWWWW....','..WWWWWWWWRWW...','.WWWWWWRWWWWWW..','......KKK.......','......KKK.......','.....RRRRR......'],
  gift:['....WW..WW......','....WRWWRW......','.....WWWW.......','..RRRRWWRRRR....','..RRRRWWRRRR....','..WWWWWWWWWW....','..WWWWWWWWWW....','...RRRWWRRR.....','...RRRWWRRR.....','...RRRWWRRR.....','...RRRWWRRR.....','...RRRWWRRR.....','...RRRWWRRR.....','...RRRWWRRR.....'],
  star:['.......R........','.......R........','......RRR.......','...RRRRRRRRR....','....RRRRRRR.....','.....RRRRR......','....RRR.RRR.....','....RR...RR.....']
 };
 function sprite(kind,cls){const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 16 16');svg.setAttribute('class','christmas-sprite '+cls);svg.setAttribute('aria-hidden','true');svg.setAttribute('shape-rendering','crispEdges');const palette={R:'#f04964',W:'#ffffff',F:'#ffe2d3',K:'#571725'};for(const [y,row]of sprites[kind].entries())for(const [x,c]of [...row].entries())if(palette[c]){const rect=document.createElementNS('http://www.w3.org/2000/svg','rect');for(const [key,value]of Object.entries({x,y,width:1,height:1,fill:palette[c]}))rect.setAttribute(key,value);svg.append(rect);}return svg;}
 const controls=document.createElement('div');controls.className='season-controls christmas-controls';
 const theme=document.createElement('button'),motion=document.createElement('button');theme.type=motion.type='button';controls.append(theme,motion);header.prepend(controls);
 const scene=document.createElement('div');scene.className='christmas-scene';scene.setAttribute('aria-label','Edición navideña pixel de INVEX');
 const label=document.createElement('div');label.className='christmas-label';
 const kicker=document.createElement('span');kicker.textContent='INVEX / EDICIÓN NAVIDEÑA';
 const title=document.createElement('strong');title.textContent='La operación sigue brillando.';
 const subtitle=document.createElement('small');subtitle.textContent='EL MISMO EQUIPO. UNA TEMPORADA PARA CONECTAR.';label.append(kicker,title,subtitle);
 const art=document.createElement('div');art.className='christmas-art';art.setAttribute('aria-hidden','true');art.append(sprite('star','christmas-star'),sprite('santa','christmas-santa'),sprite('gift','christmas-gift'),sprite('tree','christmas-tree'));
 const snow=document.createElement('div');snow.className='christmas-snow';snow.setAttribute('aria-hidden','true');scene.append(snow,label,art);header.append(scene);
 let enabled=get('invex-christmas-theme-2026')!=='classic';
 function apply(){root.classList.remove('halloween');root.classList.toggle('navidad',enabled);scene.hidden=!enabled;motion.hidden=!enabled;theme.textContent=enabled?'Ver tema clásico':'Ver tema navideño';theme.setAttribute('aria-pressed',String(enabled));}
 theme.addEventListener('click',()=>{enabled=!enabled;set('invex-christmas-theme-2026',enabled?'christmas':'classic');apply();});apply();
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');let paused=reduced.matches||get('invex-animation')==='paused';
 function pause(){root.classList.toggle('season-paused',paused);motion.textContent=paused?'Activar animación':'Pausar animación';motion.setAttribute('aria-pressed',String(paused));}
 motion.addEventListener('click',()=>{paused=!paused;set('invex-animation',paused?'paused':'running');pause();});
 reduced.addEventListener('change',event=>{if(event.matches){paused=true;pause();}});pause();
})();
