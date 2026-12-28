'use strict';
(() => {
const $ = id => document.getElementById(id);
const el = (tag, text, cls) => { const n = document.createElement(tag); if(text !== undefined) n.textContent=text; if(cls) n.className=cls; return n; };
const data = window.INVEX_DATA;
if(!data || !Array.isArray(data.stores)) { $('error').hidden=false; $('error').textContent='No se pudieron cargar los datos. Ejecuta actualizar.py y comprueba que site/data.js esté publicado.'; $('export').disabled=true; return; }
const num = n => new Intl.NumberFormat('es-MX').format(n);
const date = s => new Intl.DateTimeFormat('es-MX',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Mexico_City'}).format(new Date(s));
const pct = (a,b) => b ? (100*a/b).toFixed(1)+'%' : '—';
const sum = (rows,key) => rows.reduce((a,r)=>a+r[key],0);
const operating = data.stores.filter(s=>s.status==='OPERANDO');

$('updated').textContent=date(data.updatedAt);
$('cutoff').textContent=data.cutoff ? 'Último día con captura: '+data.cutoff : 'Sin captura de asistencia';
$('period').textContent=new Intl.DateTimeFormat('es-MX',{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(data.period+'-01T12:00:00Z')).toUpperCase();
function bar(value,max,light=false){const wrap=el('div',undefined,'bar'+(light?' light':''));const fill=el('i');fill.style.width=(max?100*value/max:0)+'%';wrap.append(fill);return wrap;}
const coverageControls=el('div',undefined,'coverage-filters');
const coverageRegion=el('select');coverageRegion.id='coverage-region';coverageRegion.setAttribute('aria-label','Región de cobertura');coverageRegion.append(new Option('Todas las regiones',''));
for(const r of [...new Set(data.stores.map(s=>s.region))].sort((a,b)=>a.localeCompare(b,'es',{numeric:true})))coverageRegion.append(new Option(r,r));
const coverageStore=el('select');coverageStore.id='coverage-store';coverageStore.setAttribute('aria-label','Tienda de cobertura');
const general=el('button','Ver general');general.type='button';
const contract=el('select');contract.id='coverage-contract';contract.setAttribute('aria-label','Tipo de contrato de cobertura');
for(const [value,label]of [['','Cobertura general'],['salary','Activos sueldo base'],['commission','Activos comisionistas']])contract.append(new Option(label,value));
const contractLabel=el('label');contractLabel.append(el('span','Cobertura por contrato'),contract);coverageControls.append(contractLabel);
const contractStore=s=>contract.value?{...s,...s.contracts?.[contract.value]}:s;
window.INVEX_COVERAGE_STORE=contractStore;
for(const [title,control]of [['Región',coverageRegion],['Tienda',coverageStore]]){const label=el('label');label.append(el('span',title),control);coverageControls.append(label);}coverageControls.append(general);$('kpis').before(coverageControls);
const coverageSummary=el('p',undefined,'note');coverageSummary.setAttribute('role','status');coverageControls.after(coverageSummary);
function coverageStoreOptions(){const previous=coverageStore.value;coverageStore.replaceChildren(new Option('Todas las tiendas',''));for(const s of data.stores.filter(s=>!coverageRegion.value||s.region===coverageRegion.value).sort((a,b)=>a.name.localeCompare(b.name,'es')))coverageStore.append(new Option(s.id+' · '+s.name,s.id));if([...coverageStore.options].some(o=>o.value===previous))coverageStore.value=previous;}
const storeMaps=el('div',undefined,'coverage-store-maps');storeMaps.id='coverage-store-maps';$('cobertura').append(storeMaps);
function drawStoreMaps(stores){
 storeMaps.replaceChildren();
 const heading=el('div',undefined,'section-title');heading.append(el('h2','Cobertura por tienda'),el('span','MAPAS POR SOCIO'));storeMaps.append(heading);
 for(const [prefix,title]of [['SAMS','SAMS'],['WM','WALMART'],['CH','CHEDRAUI']]){
  const panel=el('article',undefined,'panel coverage-map-panel');panel.setAttribute('aria-label','Mapa de cobertura '+title);
  const selected=stores.filter(s=>s.status==='OPERANDO'&&s.id.split(' ')[0]===prefix).sort((a,b)=>a.id.localeCompare(b.id,'es',{numeric:true}));
  const top=el('div',undefined,'panel-title');top.append(el('h3',title),el('span',selected.length+' tiendas','tag'));panel.append(top);
  const grid=el('div',undefined,'coverage-map-grid');
  for(const s of selected){
   const evaluated=s.status==='OPERANDO'&&s.required>0;const value=evaluated?100*s.covered/s.required:null;
   const cls=value===null?'unknown':value>=100?'full':value>=50?'partial':'low';
   const card=el('article',undefined,'coverage-map-tile '+cls);card.dataset.store=s.id;card.dataset.level=cls;
   card.append(el('span',s.id,'coverage-map-id'),el('strong',s.name,'coverage-map-name'),el('b',value===null?'Sin evaluar':value.toFixed(1)+'%','coverage-map-percent'),el('small',evaluated?s.covered+' de '+s.required+' plazas cubiertas':s.status==='OPERANDO'?'Sin plantilla requerida':s.status));
   card.title=s.id+' · '+s.name+' · '+s.region+' · '+s.active+' activos · '+s.gap+' vacantes';grid.append(card);
  }
  if(!selected.length)grid.append(el('p','No hay tiendas de este socio con los filtros seleccionados.','note'));
  panel.append(grid);storeMaps.append(panel);
 }
}
function drawCoverage(){
 const all=data.stores.filter(s=>(!coverageRegion.value||s.region===coverageRegion.value)&&(!coverageStore.value||s.id===coverageStore.value)).map(contractStore);const rows=all.filter(s=>s.status==='OPERANDO');
 const required=sum(rows,'required'),active=sum(rows,'active'),covered=sum(rows,'covered'),gap=sum(rows,'gap');
 for(const id of ['kpis','legend','profiles','regions','statuses'])$(id).replaceChildren();
 for(const [label,value,foot]of [['Tiendas operando',rows.length,'Tiendas operando en la selección'],['Plantilla requerida',required,'Promotores y sublíderes requeridos'],['Personal activo',active,'Personal elegible de las tiendas seleccionadas'],['Vacantes',gap,'Personas faltantes por tienda; sin compensar excedentes de otras tiendas']]){const card=el('article',undefined,'kpi');card.append(el('div',label,'kpi-label'),el('strong',num(value)),el('small',foot));$('kpis').append(card);}
 $('percent').textContent=pct(covered,required);$('donut').style.setProperty('--fill',required?100*covered/required+'%':'0%');$('donut').setAttribute('role','img');$('donut').setAttribute('aria-label','Cobertura de plazas: '+pct(covered,required));
 for(const [label,n]of [['Plazas cubiertas',covered],['Vacantes',gap],['Excedentes por tienda',sum(rows,'extra')]]){const row=el('div');row.append(el('span',label),el('strong',num(n)));$('legend').append(row);}
 const unknownProfiles=rows.some(s=>s.profileTargetsScope==='unspecified');
 const salaryReference=!contract.value&&rows.some(s=>s.profileTargetsScope==='salary');
 for(const [title,r,a]of [['Promotores',sum(rows,'requiredProm'),sum(rows,'activeProm')],['Sublíderes',sum(rows,'requiredSub'),sum(rows,'activeSub')]]){const block=el('div',undefined,'profile');block.append(el('strong',title));for(const [label,n,light]of [...(unknownProfiles?[]:[[salaryReference?'Requeridos SB (referencia)':'Requeridos',r,true]]),['Activos',a,false]]){const row=el('div',undefined,'bar-line');row.append(el('span',label),bar(n,Math.max(r,a),light),el('strong',num(n)));block.append(row);}$('profiles').append(block);}
 if(unknownProfiles)$('profiles').append(el('p','La meta comisionista es total; la base no desglosa sus plazas entre promotores y sublíderes.','note'));
 const regions={};for(const s of rows)regions[s.region]=(regions[s.region]||0)+s.gap;for(const [r,n]of Object.entries(regions).sort((a,b)=>b[1]-a[1])){const row=el('div',undefined,'region-row');row.append(el('span',r),bar(n,Math.max(0,...Object.values(regions))),el('strong',num(n)));$('regions').append(row);}
 const statuses={};for(const s of all)statuses[s.status]=(statuses[s.status]||0)+1;for(const [status,n]of Object.entries(statuses)){const row=el('div');row.append(el('span',status||'Sin estatus'),el('strong',num(n)));$('statuses').append(row);}
 drawStoreMaps(all);
 const separated=rows.length>0&&rows.every(s=>s.contractTargetsSeparated);
 coverageSummary.textContent=num(all.length)+' tiendas en la selección · '+num(rows.length)+' operando. '+(contract.value?(separated?(contract.value==='salary'?'Meta propia de sueldo base, según plantilla autorizada SB.':'Meta propia de comisionistas: HEADCOUNT comercial menos plantilla autorizada SB.')+' Vacantes por esquema y tienda; los excedentes de otro esquema no las compensan.':'Solo '+contract.selectedOptions[0].text+'. Referencia: plantilla general de la tienda.'):'Plantilla general = sueldo base + comisionistas. KPI y gráficas calculadas con estos filtros.');
 $('cobertura').querySelector('h2').textContent=contract.value?'Cobertura · '+contract.selectedOptions[0].text:'Cobertura general';
 if(contract.value){const labels=$('kpis').querySelectorAll('.kpi-label');labels[3].textContent=separated?'Vacantes del esquema':'Faltante frente a plantilla general';}
 $('scope').textContent=coverageStore.value||coverageRegion.value||'Vista nacional';
 window.INVEX_COVERAGE_SELECTION=all.map(s=>s.id);window.dispatchEvent(new CustomEvent('invex:coverage-filter',{detail:window.INVEX_COVERAGE_SELECTION}));
}
coverageRegion.addEventListener('change',()=>{coverageStoreOptions();drawCoverage();});coverageStore.addEventListener('change',drawCoverage);general.addEventListener('click',()=>{coverageRegion.value='';coverageStoreOptions();coverageStore.value='';drawCoverage();});coverageStoreOptions();drawCoverage();
contract.addEventListener('change',drawCoverage);
for(const [value,label]of [['salary','Cobertura · Sueldo base'],['commission','Cobertura · Comisionistas']]){const link=el('a',label);link.href='#cobertura';link.addEventListener('click',()=>{contract.value=value;drawCoverage();});document.querySelector('.nav-submenu a[href="#tiendas"]').before(link);}
document.querySelector('.nav-submenu a[href="#cobertura"]').addEventListener('click',()=>{contract.value='';drawCoverage();});
for(const status of [...new Set(data.stores.map(s=>s.status))])if(status!=='OPERANDO')$('status').append(new Option(status,status));
for(const region of [...new Set(data.stores.map(s=>s.region))].sort((a,b)=>a.localeCompare(b,'es',{numeric:true})))$('region').append(new Option(region,region));
let page=1, filtered=[]; const pageSize=12;
function filter(){ const q=$('search').value.trim().toLocaleLowerCase('es'); filtered=data.stores.filter(s=>(!q||[s.id,s.name,s.city,s.state].join(' ').toLocaleLowerCase('es').includes(q))&&(!$('region').value||s.region===$('region').value)&&(!$('status').value||s.status===$('status').value)&&(!$('gap').value||(s.status==='OPERANDO'&&($('gap').value==='gap'?s.gap>0:$('gap').value==='zero'?s.active===0:s.gap===0)))).sort((a,b)=>b.gap-a.gap||a.name.localeCompare(b.name,'es'));page=1;render(); }
function render(){ $('rows').replaceChildren();const maxPage=Math.max(1,Math.ceil(filtered.length/pageSize));page=Math.min(page,maxPage);for(const s of filtered.slice((page-1)*pageSize,page*pageSize)){const tr=el('tr');const name=el('td');name.append(el('strong',s.name),el('small',s.id+' · '+s.city));tr.append(name,el('td',s.region),el('td',s.status)); for(const value of [s.status==='OPERANDO'?s.activeProm+' / '+s.requiredProm:'—',s.status==='OPERANDO'?s.activeSub+' / '+s.requiredSub:'—',s.status==='OPERANDO'?s.active:'—'])tr.append(el('td',String(value)));const td=el('td');td.append(el('span',s.status==='OPERANDO'?String(s.gap):'—','badge'+(s.gap?' gap':'')));tr.append(td);const adjustment=el('td',s.status==='OPERANDO'?String(s.profileAdjustment||0):'—');adjustment.title='Plazas que requieren ajustar el perfil, además de las vacantes de plantilla. Revisa activos y requeridos de cada perfil.';tr.append(adjustment);const coverage=el('td',s.status==='OPERANDO'?pct(s.covered,s.required):'—');if(s.required){const b=el('div',undefined,'tiny-bar');const i=el('i');i.style.width=100*s.covered/s.required+'%';b.append(i);coverage.append(b);}tr.append(coverage);$('rows').append(tr);} if(!filtered.length){const cell=el('td','No hay tiendas con estos filtros.');cell.colSpan=9;const row=el('tr');row.append(cell);$('rows').append(row);} $('count').textContent=num(filtered.length)+' tiendas · Vacantes: personas faltantes. Ajuste de perfil: plazas ocupadas con otro perfil; revisa el desglose.';$('range').textContent=filtered.length ? ((page-1)*pageSize+1)+'–'+Math.min(page*pageSize,filtered.length)+' de '+num(filtered.length) : '0 tiendas';$('page').textContent=page+' / '+maxPage;$('prev').disabled=page<=1;$('next').disabled=page>=maxPage; }
for(const id of ['search','region','status','gap'])$(id).addEventListener(id==='search'?'input':'change',filter);
$('clear').addEventListener('click',()=>{$('search').value='';$('region').value='';$('gap').value='';$('status').value='OPERANDO';filter();});$('prev').addEventListener('click',()=>{page--;render();});$('next').addEventListener('click',()=>{page++;render();});filter();
$('export').addEventListener('click',()=>{const quote=v=>'"'+String(/^[=+@\-\t\r]/.test(String(v))?'\''+v:v).replaceAll('"','""')+'"';const rows=[['Tienda','Determinante','Región','Ciudad','Estatus','Promotores requeridos','Sublíderes requeridos','Activos','Vacantes','Cobertura'],...filtered.map(s=>[s.name,s.id,s.region,s.city,s.status,s.requiredProm,s.requiredSub,s.active,s.gap,s.status==='OPERANDO'?pct(s.covered,s.required):''])];const blob=new Blob(['\ufeff'+rows.map(r=>r.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});const url=URL.createObjectURL(blob);const a=el('a');a.href=url;a.download='INVEX_cobertura_'+data.period+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
const labels={A:'Asistencia',F:'Falta',R:'Retardo',V:'Vacaciones',I:'Incapacidad',...data.codeLabels};
if(!window.INVEX_PORTABLE){
const attendanceStyle=el('link');attendanceStyle.rel='stylesheet';attendanceStyle.href='asistencia.css';document.head.append(attendanceStyle);
const operationStyle=el('link');operationStyle.rel='stylesheet';operationStyle.href='operacion.css?v=detalle-auto-20261013';document.head.append(operationStyle);
const operationData=el('script');operationData.src='operacion-data.js?v='+Date.now();operationData.onload=()=>{const module=el('script');module.src='operacion.js?v=mapas-registro-20261028';document.head.append(module);};document.head.append(operationData);
}
const allCodes={};for(const day of data.attendance)for(const [code,n] of Object.entries(day.codes))allCodes[code]=(allCodes[code]||0)+n;
const monthDays=new Date(Date.UTC(Number(data.period.slice(0,4)),Number(data.period.slice(5,7)),0)).getUTCDate();
const dayLabel=d=>String(d).padStart(2,'0')+'/'+data.period.slice(5,7)+'/'+data.period.slice(0,4);
const clock=n=>n==null?'—':String(Math.floor(Math.round(n)%1440/60)).padStart(2,'0')+':'+String(Math.round(n)%60).padStart(2,'0');
const duration=n=>n==null?'—':Math.floor(Math.round(n)/60)+' h '+String(Math.round(n)%60).padStart(2,'0')+' min';
const hoursPanel=el('div',undefined,'hours-panel');hoursPanel.append(el('h3','Horas de entrada y salida'));const hoursCards=el('div',undefined,'hours-cards');hoursPanel.append(hoursCards,el('p','Entr y Sal corresponden al día que las precede en el Excel. 00:00:00 y las celdas vacías se tratan como sin registro. La duración es el intervalo entre checadas del mismo día, sin descontar descansos; no representa horas trabajadas.','note'));$('timeline').before(hoursPanel);
const dailyPanel=el('div',undefined,'daily-panel');dailyPanel.append(el('h3','Detalle por día del mes'));const dailyWrap=el('div',undefined,'table-wrap');const dailyTable=el('table');const head=el('thead');const headerRow=el('tr');for(const title of ['Día','Asistencia · A','Falta · F','Retardo · R','Vacaciones · V','Incapacidad · I','Otros códigos','Entradas','Salidas','Pares completos','Duración promedio'])headerRow.append(el('th',title));head.append(headerRow);const dailyRows=el('tbody');dailyTable.append(head,dailyRows);dailyWrap.append(dailyTable);dailyPanel.append(dailyWrap);$('timeline').after(dailyPanel);
function summarizeHours(days){const summary={entries:0,exits:0,completePairs:0,durationPairs:0,durationMinutes:0,incompletePairs:0,reversedPairs:0,entryFirst:null,entryLast:null,exitFirst:null,exitLast:null};for(const day of days){const h=day.hours||{};for(const key of ['entries','exits','completePairs','durationPairs','durationMinutes','incompletePairs','reversedPairs'])summary[key]+=h[key]||0;for(const key of ['entryFirst','exitFirst'])if(h[key]!=null)summary[key]=summary[key]==null?h[key]:Math.min(summary[key],h[key]);for(const key of ['entryLast','exitLast'])if(h[key]!=null)summary[key]=summary[key]==null?h[key]:Math.max(summary[key],h[key]);}return summary;}
$('day').append(new Option('Todo el periodo',''));for(let d=1;d<=monthDays;d++)$('day').append(new Option(dayLabel(d),String(d)));
function attendance(){const selected=data.attendance.find(d=>String(d.day)===$('day').value);const isDay=$('day').value!=='';const codes=isDay?(selected?.codes||{}):allCodes;$('attendance').replaceChildren();if(!Object.keys(codes).length)$('attendance').append(el('p','Sin códigos capturados para '+(isDay?dayLabel(Number($('day').value)):'este periodo')+'.'));for(const [code,n] of Object.entries(codes).sort((a,b)=>b[1]-a[1])){const box=el('div',undefined,'code');box.append(el('span',labels[code]||'Código sin catálogo'),el('strong',num(n)),el('small','Clave '+code));$('attendance').append(box);}const h=summarizeHours(isDay?(selected?[selected]:[]):data.attendance);hoursCards.replaceChildren();for(const [title,value,foot] of [['Entradas registradas',num(h.entries),'Rango '+clock(h.entryFirst)+' a '+clock(h.entryLast)],['Salidas registradas',num(h.exits),'Rango '+clock(h.exitFirst)+' a '+clock(h.exitLast)],['Pares completos',num(h.completePairs),num(h.incompletePairs)+' registros con una sola hora'],['Duración promedio',h.durationPairs?duration(h.durationMinutes/h.durationPairs):'—',num(h.durationPairs)+' pares válidos · '+num(h.reversedPairs)+' salidas anteriores']]){const card=el('div',undefined,'hour-card');card.append(el('span',title),el('strong',value),el('small',foot));hoursCards.append(card);}for(const n of $('timeline').children)n.classList.toggle('current',n.dataset.day===$('day').value);for(const row of dailyRows.children)row.classList.toggle('selected-day',row.dataset.day===$('day').value);}
for(let d=1;d<=monthDays;d++){const record=data.attendance.find(day=>day.day===d);const tr=el('tr');tr.dataset.day=d;tr.append(el('td',dayLabel(d)));if(!record){const cell=el('td','Sin captura');cell.colSpan=10;tr.append(cell);}else{const codes=record.codes;const h=record.hours||{};for(const code of ['A','F','R','V','I'])tr.append(el('td',num(codes[code]||0)));tr.append(el('td',Object.entries(codes).filter(([code])=>!['A','F','R','V','I'].includes(code)).map(([code,n])=>code+': '+num(n)).join(' · ')||'—'));for(const key of ['entries','exits','completePairs'])tr.append(el('td',num(h[key]||0)));tr.append(el('td',h.durationPairs?duration(h.durationMinutes/h.durationPairs):'—'));}dailyRows.append(tr);}
const maxRecords=Math.max(1,...data.attendance.map(d=>Object.values(d.codes).reduce((a,b)=>a+b,0)));for(const day of data.attendance){const total=Object.values(day.codes).reduce((a,b)=>a+b,0);const block=el('div',undefined,'daybar');block.dataset.day=day.day;block.title='Día '+day.day+': '+total+' códigos';const i=el('i');i.style.height=70*total/maxRecords+'px';block.append(i,el('span',String(day.day)));$('timeline').append(block);}$('day').addEventListener('change',attendance);attendance();
for(const source of data.sources){const block=el('div',source.name,'source');block.append(el('small','Modificado: '+date(source.modifiedAt)));$('sources').append(block);}for(const [label,n] of Object.entries(data.warnings))$('warnings').append(el('p',label+': '+num(n)));
const navLinks=[...document.querySelectorAll('nav a')];for(const link of navLinks)link.addEventListener('click',()=>{for(const other of navLinks)other.classList.toggle('selected',other===link);});if('IntersectionObserver' in window){const observer=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting)for(const link of navLinks)link.classList.toggle('selected',link.hash==='#'+entry.target.id);},{rootMargin:'-10% 0px -70% 0px'});for(const section of document.querySelectorAll('main section'))observer.observe(section);}
})();
