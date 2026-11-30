const fs=require('fs'),vm=require('vm'),assert=require('assert');
const context={window:{},TextDecoder};vm.runInNewContext(fs.readFileSync('sitio/lector-cuponera.js','utf8'),context);
const {dailyBlocks,dailyRecord}=context.window.INVEX_CUPONERA_READER;
const days=Array(15).fill(null),heads=Array(15).fill(null),row=Array(15).fill(null);
for(const anchor of [1,8]){days[anchor]='2026-11-29';for(const [offset,label]of [[0,'ING'],[1,'APS'],[3,'P0'],[5,'AHORRA+']])heads[anchor+offset]=label;for(const [offset,value]of [[0,10],[1,4],[3,1],[5,3]])row[anchor+offset]=value;}
const blocks=dailyBlocks(days,heads,new Set(['2026-11-29']));assert.equal(blocks.length,1);
const legacy=Array(15).fill(null);legacy[2]='2026-11-29';legacy[9]='2026-11-29';assert.equal(JSON.stringify(dailyBlocks(legacy,heads,new Set(['2026-11-29']))),JSON.stringify(blocks));
assert.equal(JSON.stringify(dailyRecord(row,blocks[0][1],'2026-11-29')),JSON.stringify({p0:1,ahorra:3,approved:4,income:10}));
row[11]=2;assert.throws(()=>dailyRecord(row,blocks[0][1],'2026-11-29'),/datos distintos/);
console.log('Fecha sobre ING y duplicados idénticos/conflictivos verificados.');
