const {test}=require('node:test'), assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const D=require('../curriculum-data.js');
const ROOT=path.join(__dirname,'..');
let A;try{A=require('../curriculum-art.js')}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e;}
const lesson=id=>D.byId[id];
const item=(id,variant)=>lesson(id).variants.find(v=>v.id===variant);
test('65 distinct Pickle assets are exposed through learning content and cached offline',()=>{
 assert.ok(A,'Missing curriculum illustration registry');
 const names=new Set();
 for(const l of D.skills)for(const v of l.variants){
  for(const a of [...(A.choices(l.id,v)||[]),A.counter(v),A.display(l.id,v),...A.feedback(l.id,v)].filter(Boolean))names.add(a);
 }
 assert.equal(names.size,65);
 for(const name of names){const p=path.join(ROOT,'assets/pickle-v22',name+'.webp'); const b=fs.readFileSync(p);assert.equal(b.toString('ascii',0,4),'RIFF');assert.equal(b.toString('ascii',8,12),'WEBP');assert.ok(b.length>2000);assert.ok(fs.readFileSync(path.join(ROOT,'sw.js'),'utf8').includes('./assets/pickle-v22/'+name+'.webp'),name);}
});
test('every choice in sorting and original listening/reading is illustrated equally, with original options intact',()=>{
 assert.ok(A,'Missing curriculum illustration registry');
 for(const l of ['play-sort','en-listen','en-word-read'])for(const v of lesson(l).variants){const a=A.choices(l,v);if(v.id.startsWith('listen-v21-')) {assert.equal(a,null);continue;}assert.equal(a.length,v.options.length,v.id);assert.equal(new Set(a).size,v.options.length,v.id);}
 for(const l of ['ko-reading','ko-evidence','ko-context-spell','ma-clock','play-shapes','play-data','play-safety'])for(const v of lesson(l).variants)assert.equal(A.choices(l,v),null,v.id);
 assert.equal(A.choices('play-pattern',item('play-pattern','pattern-8')),null);
 const cap=item('en-sentence','sentence-s4');assert.equal(A.choices('en-sentence',cap)[cap.options.indexOf('모자')],'en_cap','The spoken word cap must depict a baseball cap');
});
test('no comprehension or safety images before answering; math counters keep object and count semantics',()=>{
 assert.ok(A,'Missing curriculum illustration registry');
 for(const l of ['ko-reading','ko-evidence','play-story','play-safety','en-text-read','en-sentence'])for(const v of lesson(l).variants)assert.equal(A.display(l,v),null,v.id);
 assert.deepEqual(A.feedback('ko-reading',item('ko-reading','read-1')),['scene_seed','scene_sprout']);
 assert.equal(A.counter(item('ma-count','count-10-단추')),'math_unit_button');
 assert.equal(A.counter(item('ma-bond','bond-v21-split-5-1')),'math_unit_marble');
 assert.equal(A.counter(item('ko-syllable','syll-사과')),null);
});
